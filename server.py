"""
餐盘日记 Agent 后端
API：POST /agent/chat  — 自然语言 → 智能路由 → 返回食谱/营养
独立部署到阿里云，Open WebUI 通过工具调用
"""

import os, json, logging, time, sqlite3
from enum import Enum
from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from fastapi import FastAPI, HTTPException, Query, Path as FPath, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
import uvicorn
import requests
import jwt
from passlib.context import CryptContext

from data import FOODS, RECIPES
from nutrition import calculate_bmr, calculate_tdee, get_target_calories, calculate_bmi, classify_bmi

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("meal-agent")

app = FastAPI(title="Meal Agent API", version="1.2")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://121.196.231.160"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DEEPSEEK_KEY = os.environ["DEEPSEEK_API_KEY"]
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"

if not DEEPSEEK_KEY:
    logger.critical("DEEPSEEK_API_KEY 未设置！/agent/chat 将无法工作")
    DEEPSEEK_KEY = ""

# ============================================================
# JWT 认证
# ============================================================

import secrets
import threading

JWT_SECRET = os.getenv("JWT_SECRET", "")
if not JWT_SECRET:
    JWT_SECRET = secrets.token_hex(32)
    logger.warning("JWT_SECRET 未设置，已自动生成随机密钥（服务重启后旧 token 全部失效）")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 168  # 7 天

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__truncate_error=True)
security = HTTPBearer()
DB_PATH = "/opt/meal-agent/users.db"

_rate_lock = threading.Lock()
_rate_buckets: dict[str, float] = {}  # user_id → last_call

def _init_db():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()
    finally:
        conn.close()

_init_db()

# ---- 请求模型 ----

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def password_byte_check(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("密码字节数超过限制")
        return v

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=20)
    password: str = Field(..., min_length=1, max_length=72)

    @field_validator("password")
    @classmethod
    def password_byte_check(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("密码字节数超过限制")
        return v

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str

# ---- 核心函数 ----

def _get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_access_token(user_id: int, username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS)
    payload = {"sub": str(user_id), "username": username, "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token, JWT_SECRET, algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub", "username"]}
        )
        user_id = int(payload["sub"])
        username = payload["username"]
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise HTTPException(401, "Token 无效或已过期")
    # 确认用户仍存在且用户名一致
    conn = _get_conn()
    try:
        row = conn.execute("SELECT id, username FROM users WHERE id = ? AND username = ?", (user_id, username)).fetchone()
        if not row:
            raise HTTPException(401, "用户不存在或已变更")
    finally:
        conn.close()
    return {"user_id": user_id, "username": row["username"]}

MEAL_TYPES = ("breakfast", "lunch", "dinner")
RECIPE_ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"
GOALS = ("lose", "gain", "maintain")
GENDERS = ("male", "female")

# ============================================================
# 请求模型（Codex 建议：严格 Pydantic 防御提示注入）
# ============================================================

class GoalEnum(str, Enum):
    lose = "lose"
    gain = "gain"
    maintain = "maintain"

class GenderEnum(str, Enum):
    male = "male"
    female = "female"

class BodyInfo(BaseModel):
    gender: GenderEnum = GenderEnum.male
    weight_kg: float = Field(default=70, ge=30, le=300, description="体重(kg)")
    height_cm: float = Field(default=175, ge=100, le=250, description="身高(cm)")
    age: int = Field(default=30, ge=10, le=120)
    goal: GoalEnum = GoalEnum.lose

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    context: BodyInfo | None = None

    @field_validator("message")
    @classmethod
    def message_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("消息不能为空白")
        return v.strip()

class ChatResponse(BaseModel):
    reply: str
    recipes: list = Field(default_factory=list)
    status: str = "ok"  # ok | degraded | error（给监控用，不影响用户看到的回复）

class NutritionRequest(BodyInfo):
    pass

class MealTypeEnum(str, Enum):
    breakfast = "breakfast"
    lunch = "lunch"
    dinner = "dinner"

# ============================================================
# 工具函数
# ============================================================

def tool_search_recipes(meal_type: str | None = None, ingredient: str | None = None,
                        tag: str | None = None, max_calories: int | None = None,
                        limit: int = 20):
    """搜索食谱，内部也做 clamp"""
    limit = max(1, min(limit, 50))
    results = RECIPES.copy()
    if meal_type and meal_type in MEAL_TYPES:
        results = [r for r in results if r["meal_type"] == meal_type]
    if ingredient:
        ing = ingredient.strip()
        results = [r for r in results if any(ing in i["name"] for i in r["ingredients"])]
    if tag:
        t = tag.strip()
        results = [r for r in results if t in r["tags"]]
    if max_calories is not None:
        results = [r for r in results if r["calories"] <= max_calories]
    return results[:limit]

def tool_get_recipe(recipe_id: str):
    for r in RECIPES:
        if r["id"] == recipe_id:
            return r
    return None

def tool_list_foods(category: str | None = None):
    if category:
        return [f for f in FOODS if f["category"] == category]
    return FOODS

def tool_nutrition(body: BodyInfo):
    """Codex: 统一的 BodyInfo schema，防御数值异常"""
    if body.height_cm == 0:
        raise HTTPException(400, "身高不能为 0")
    bmr = calculate_bmr(body.gender.value, body.weight_kg, body.height_cm, body.age)
    tdee = calculate_tdee(bmr)
    target = get_target_calories(tdee, body.goal.value)
    bmi = calculate_bmi(body.height_cm, body.weight_kg)
    return {"bmr": round(bmr), "tdee": tdee, "target": target, "bmi": bmi, "bmi_label": classify_bmi(bmi)}

# ============================================================
# 限速器（简单令牌桶）
# ============================================================

_chat_last_call = 0.0
_CHAT_MIN_INTERVAL = 2.0  # 最小请求间隔（秒）

_system_prompt_cache: str | None = None

def _rate_limit_check(user_id: int):
    global _rate_lock, _rate_buckets
    with _rate_lock:
        now = time.monotonic()
        key = str(user_id)
        last = _rate_buckets.get(key, 0)
        if now - last < _CHAT_MIN_INTERVAL:
            raise HTTPException(429, f"请求过于频繁，请 {_CHAT_MIN_INTERVAL - (now - last):.0f} 秒后重试")
        _rate_buckets[key] = now

# ============================================================
# System Prompt（带缓存）
# ============================================================

def build_system_prompt() -> str:
    global _system_prompt_cache
    if _system_prompt_cache:
        return _system_prompt_cache
    recipe_texts = []
    for r in RECIPES:
        ings = "、".join(f"{i['name']}({i['amount']})" for i in r["ingredients"])
        recipe_texts.append(f"- [{r['id']}] {r['name']} | {r['calories']}kcal | {r['meal_type']} | {r['tags']} | 食材:{ings}")
    
    food_cats = {}
    for f in FOODS:
        food_cats.setdefault(f["category"], []).append(f["name"])
    food_list = "\n".join(f"  {cat}: {', '.join(items)}" for cat, items in food_cats.items())

    prompt = f"""你是「今日配餐」AI 配餐顾问。你拥有一个包含 {len(RECIPES)} 道食谱和 {len(FOODS)} 种食材的知识库。

【你的能力】
1. 根据用户的需求推荐食谱（按餐段、食材、热量、标签筛选）
2. 计算用户的营养数据（BMR/TDEE/BMI）
3. 回答食材相关问题

【回复规则】
- 每次推荐食谱必须标注热量和烹饪时长
- 如果用户问了知识库外的问题，如实告知
- 用自然友好的语气，像一位懂营养的朋友

【知识库·食材库】
{food_list}

【知识库·食谱库】
{chr(10).join(recipe_texts)}
"""
    _system_prompt_cache = prompt
    return prompt

# ============================================================
# Agent 核心
# ============================================================

def agent_chat(message: str, context: BodyInfo | None = None) -> dict:
    system = build_system_prompt()
    
    # Codex: 严格 schema 防御提示注入，用 enum 限制 gender/goal
    extra_context = ""
    if context:
        nut = tool_nutrition(context)
        extra_context = (
            "\n\n【用户身体数据】\n"
            f"性别: {context.gender.value}, 体重: {context.weight_kg}kg, 身高: {context.height_cm}cm\n"
            f"BMR: {nut['bmr']}kcal, TDEE: {nut['tdee']}kcal, "
            f"目标摄入: {nut['target']['min']}-{nut['target']['max']}kcal, BMI: {nut['bmi']}({nut['bmi_label']})"
        )

    try:
        resp = requests.post(
            DEEPSEEK_URL,
            headers={"Authorization": f"Bearer {DEEPSEEK_KEY}", "Content-Type": "application/json"},
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": system + extra_context},
                    {"role": "user", "content": message}
                ],
                "temperature": 0.7,
                "max_tokens": 1200
            },
            timeout=25
        )
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
        return {"reply": reply, "recipes": [], "status": "ok"}
    except requests.Timeout:
        logger.error("DeepSeek 请求超时")
        return {"reply": "AI 服务响应超时，请稍后重试", "recipes": [], "status": "degraded"}
    except requests.HTTPError:
        logger.error(f"DeepSeek HTTP 错误: {resp.status_code}")
        return {"reply": "AI 服务暂时不可用（网络错误），请稍后重试", "recipes": [], "status": "degraded"}
    except Exception:
        logger.error("DeepSeek 请求异常", exc_info=True)
        return {"reply": "AI 服务暂时不可用，请稍后重试", "recipes": [], "status": "error"}

# ============================================================
# API 端点
# ============================================================

@app.post("/agent/chat", response_model=ChatResponse)
def api_chat(req: ChatRequest, user: dict = Depends(get_current_user)):
    _rate_limit_check(user["user_id"])
    result = agent_chat(req.message, req.context)
    return ChatResponse(**result)

@app.get("/health")
def health():
    return {"status": "ok"}

# ============================================================
# 认证端点
# ============================================================

@app.post("/register", response_model=AuthResponse)
def api_register(req: RegisterRequest):
    password_hash = pwd_context.hash(req.password)
    conn = _get_conn()
    try:
        conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (req.username, password_hash))
        conn.commit()
        row = conn.execute("SELECT id FROM users WHERE username = ?", (req.username,)).fetchone()
        token = create_access_token(row["id"], req.username)
        return AuthResponse(access_token=token, username=req.username)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "用户名已存在")
    finally:
        conn.close()

@app.post("/login", response_model=AuthResponse)
def api_login(req: LoginRequest):
    conn = _get_conn()
    try:
        row = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (req.username,)).fetchone()
    finally:
        conn.close()
    if not row or not pwd_context.verify(req.password, row["password_hash"]):
        raise HTTPException(401, "用户名或密码错误")
    token = create_access_token(row["id"], row["username"])
    return AuthResponse(access_token=token, username=row["username"])

# ============================================================
# 受保护端点
# ============================================================

@app.get("/recipes")
def list_recipes(
    meal_type: MealTypeEnum | None = Query(None),
    ingredient: str | None = Query(None, max_length=20),
    tag: str | None = Query(None, max_length=20),
    max_calories: int | None = Query(None, ge=0, le=5000),
    limit: int = Query(10, ge=1, le=20),
    _user: dict = Depends(get_current_user)
):
    results = tool_search_recipes(
        meal_type.value if meal_type else None,
        ingredient, tag, max_calories, limit
    )
    return {"count": len(results), "recipes": results}

@app.get("/foods")
def list_foods(
    category: str | None = Query(None, max_length=10),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    _user: dict = Depends(get_current_user)
):
    foods = tool_list_foods(category)
    total = len(foods)
    return {"total": total, "foods": foods[offset:offset+limit]}

@app.get("/recipe/{recipe_id}")
def get_recipe(recipe_id: str = FPath(..., min_length=1, max_length=64, pattern=RECIPE_ID_PATTERN),
               _user: dict = Depends(get_current_user)):
    r = tool_get_recipe(recipe_id)
    if not r:
        raise HTTPException(404, "食谱不存在")
    return r

@app.post("/nutrition")
def api_nutrition(body: NutritionRequest, _user: dict = Depends(get_current_user)):
    """Codex: 用 BodyInfo schema 防御除零/负数/溢出"""
    return tool_nutrition(body)

@app.post("/daily")
def daily_meal(body: NutritionRequest, _user: dict = Depends(get_current_user)):
    goal = body.goal.value
    cal_limit = 800 if goal == "lose" else 2000
    import random
    breakfast = [r for r in RECIPES if r["meal_type"] == "breakfast"]
    lunch = [r for r in RECIPES if r["meal_type"] == "lunch" and r["calories"] <= cal_limit]
    dinner = [r for r in RECIPES if r["meal_type"] == "dinner" and r["calories"] <= cal_limit]
    result = {
        "breakfast": random.choice(breakfast) if breakfast else None,
        "lunch": random.choice(lunch) if lunch else None,
        "dinner": random.choice(dinner) if dinner else None,
    }
    total = sum(r["calories"] for r in result.values() if r)
    result["total_calories"] = total
    return result

if __name__ == "__main__":
    print(f"🍽️  Meal Agent @ http://0.0.0.0:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
