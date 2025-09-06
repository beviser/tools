"""
Configuration file for Telegram Bot Tool
"""

# Bot Configuration
BOT_TOKEN = "8248060285:AAE_7y8YAlvEqwJx0nuV_tbwv9Zjv19fcxA"
ADMIN_KEY = "bevis"

# File paths
DATA_FILE = "bot_data.json"
LOG_FILE = "bot.log"

# Pricing (in VND)
PRICING = {
    "1d": 30000,    # 1 day
    "3d": 50000,    # 3 days
    "1w": 70000,    # 1 week
    "2w": 100000,   # 2 weeks
    "1m": 300000,   # 1 month
}

# Bot Messages
WELCOME_MESSAGE = """
🎲 **CHÀO MỪNG ĐÉN VỚI BOT TOOL TÀI XỈU** 🎲

🔥 Bot hỗ trợ dự đoán tài xỉu chính xác cao!

📋 **HƯỚNG DẪN SỬ DỤNG:**
• Gõ /menu để xem tất cả chức năng
• Gõ /chaybot <key> để đăng nhập với key
• Gõ /banggia để xem bảng giá thuê tool

⚡ **ĐẶC ĐIỂM NỔI BẬT:**
✅ Nhiều thuật toán dự đoán
✅ Tỷ lệ chính xác cao
✅ Giao diện thân thiện
✅ Hỗ trợ 24/7

💎 Liên hệ admin để thuê tool!
"""

PRICE_MESSAGE = """
💰 **BẢNG GIÁ THUÊ TOOL TÀI XỈU** 💰

🔥 **GÓI THUÊ:**
• 1 ngày: 30,000 VNĐ
• 3 ngày: 50,000 VNĐ  
• 1 tuần: 70,000 VNĐ
• 2 tuần: 100,000 VNĐ
• 1 tháng: 300,000 VNĐ

⭐ **ĐẶC QUYỀN KHI THUÊ:**
✅ Truy cập tất cả công cụ dự đoán
✅ Thuật toán AI chính xác cao
✅ Hỗ trợ 24/7
✅ Cập nhật liên tục
✅ Không giới hạn lượt sử dụng

💎 **Tool giá rẻ, nhiều chức năng!**

📞 Liên hệ admin để thuê tool ngay!
"""

# Tool configurations
TOOL_CONFIGS = {
    "toolv1": {
        "name": "TOOL V1 - DỰ ĐOÁN THEO XÍ NGẦU",
        "description": "Dự đoán dựa trên 3 xí ngầu vừa ra trong game",
        "icon": "🎲"
    },
    "toolv2": {
        "name": "TOOL V2 - DỰ ĐOÁN THEO ĐIỂM PHIÊN",
        "description": "Dự đoán theo điểm phiên và công thức chẵn/lẻ",
        "icon": "🎯"
    },
    "toolv3": {
        "name": "TOOL V3 - DỰ ĐOÁN VỊ TRÍ XÚC XẮC",
        "description": "Dự đoán vị trí xúc xắc tiếp theo",
        "icon": "🎰"
    },
    "toolv4": {
        "name": "TOOL V4 - CÔNG THỨC TOÁN HỌC",
        "description": "Dự đoán theo công thức toán học",
        "icon": "🧮"
    },
    "toolmd5": {
        "name": "TOOL MD5 - GIẢI MÃ TÀI XỈU",
        "description": "Giải mã MD5 để dự đoán tài xỉu",
        "icon": "����"
    }
}

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
        'file': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.FileHandler',
            'filename': LOG_FILE,
            'mode': 'a',
        },
    },
    'loggers': {
        '': {
            'handlers': ['default', 'file'],
            'level': 'INFO',
            'propagate': False
        }
    }
}