# 餐盘日记 AI Agent 后端

> 从"点按钮返回固定结果"的简单模式，迈向 Agent 模式——用户自然语言输入 → AI 理解意图 → 自主调用多个工具完成任务。

## 技术栈

Python / FastAPI / SQLite / JWT + bcrypt / DeepSeek API / Docker / Nginx

## 功能

- `/health` — 健康检查
- `/ask` — 自然语言对话，AI 基于食谱和食材数据库回答
- `/auth/register` — 用户注册（bcrypt 加密密码）
- `/auth/login` — JWT 鉴权登录，返回 access token
- `/auth/me` — 需携带 token，返回当前用户信息
- 限速保护 — 单 IP 每 2 秒最多 1 次请求
- Swagger 文档 — `/docs`

## 本地启动

```bash
git clone https://github.com/tylygzl/meal-agent
cd meal-agent
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # 填入 DEEPSEEK_API_KEY 和 JWT_SECRET
python server.py
# 浏览器打开 http://127.0.0.1:8001/docs
```

## 数据库

55 个食谱 + 29 种食材，SQLite 本地存储。用户表独立管理。

## 安全

| 措施 | 实现 |
|---|---|
| 密码加密 | bcrypt（自动 salt） |
| JWT 鉴权 | 24 小时过期，每次请求校验 |
| API key 隔离 | 环境变量，.gitignore 排除 |
| 限速 | 2 秒/次/用户 |
| 审计 | Codex 两轮安全审查全绿 |
| 旧 key 轮换 | 已吊销重新签发 |

## JWT 使用示例

```bash
# 注册
curl -X POST http://121.196.231.160/meal/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"123456"}'

# 登录
curl -X POST http://121.196.231.160/meal/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"123456"}'
# 返回 {"access_token": "eyJ...", "user": {...}}

# 访问保护接口
curl http://121.196.231.160/meal/auth/me \
  -H "Authorization: Bearer eyJ..."
```

## 许可

MIT