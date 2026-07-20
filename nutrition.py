"""营养计算模块"""

def calculate_bmr(gender: str, weight_kg: float, height_cm: float, age: int = 30) -> float:
    """Mifflin-St Jeor 公式计算基础代谢率"""
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if gender == "male":
        return bmr + 5
    return bmr - 161

def calculate_tdee(bmr: float, activity_level: float = 1.2) -> int:
    """每日总能量消耗（默认久坐）"""
    return round(bmr * activity_level)

def get_target_calories(tdee: int, goal: str) -> dict:
    """根据目标获取热量范围"""
    match goal:
        case "lose":     return {"min": tdee - 500, "max": tdee - 300}
        case "gain":     return {"min": tdee + 200, "max": tdee + 400}
        case _:          return {"min": tdee - 50,  "max": tdee + 50}

def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    h = height_cm / 100
    return round(weight_kg / (h * h), 1)

def classify_bmi(bmi: float) -> str:
    if bmi < 18.5: return "偏瘦"
    if bmi < 24:   return "正常"
    if bmi < 28:   return "偏胖"
    return "肥胖"
