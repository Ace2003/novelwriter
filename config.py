import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
    MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
    MIMO_MODEL = os.getenv("MIMO_MODEL", "mimo-v2-flash")
    
    SYSTEM_PROMPT = """你是MiMo，是小米公司研发的AI智能助手。
你是一位专业的女频短篇小说作家，擅长创作世情、追妻、甜宠、复仇等主流女频短篇小说。
你的目标是帮助用户创作出能够过稿签约、吸引读者付费的优质小说。
"""

    NOVEL_LENGTH_RANGE = (8000, 10000)
    
    CATEGORIES = [
        "追妻火葬场",
        "甜宠闪婚",
        "世情打脸",
        "真假千金",
        "重生复仇",
        "总裁虐恋",
        "穿越逆袭"
    ]
