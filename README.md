# Bot Tool Tài Xỉu Telegram

Bot Telegram hỗ trợ dự đoán tài xỉu với nhiều thuật toán khác nhau, được thiết kế để chạy trên Python Anywhere.

## Tính năng chính

### 🎲 Công cụ dự đoán:
- **Tool V1**: Dự đoán dựa trên 3 xí ngầu vừa ra
- **Tool V2**: Dự đoán theo điểm phiên và công thức chẵn/lẻ
- **Tool V3**: Dự đoán vị trí xúc xắc tiếp theo
- **Tool V4**: Dự đoán theo công thức toán học
- **Tool MD5**: Giải mã MD5 để dự đoán tài xỉu

### 👑 Chức năng Admin:
- Quản lý group (kích hoạt/dừng bot)
- Tạo và quản lý key người dùng
- Cấm/bỏ cấm người dùng
- Gửi thông báo đến user/group
- Xóa lịch sử chat

### 💰 Hệ thống key:
- Hỗ trợ key có thời hạn (giờ, ngày, tuần, tháng)
- Bảng giá linh hoạt
- Quản lý user và quyền truy cập

## Cài đặt

### 1. Cài đặt dependencies:
```bash
pip install -r requirements.txt
```

### 2. Cấu hình bot:
- Thay đổi `BOT_TOKEN` trong file `main.py`
- Thay đổi `ADMIN_KEY` nếu cần (mặc định: "bevis")

### 3. Chạy bot:
```bash
python main.py
```

## Cấu hình cho Python Anywhere

### 1. Upload files:
- Upload tất cả files vào thư mục project trên Python Anywhere
- Đảm bảo có quyền ghi file `bot_data.json`

### 2. Cài đặt dependencies:
```bash
pip3.10 install --user python-telegram-bot==20.7
```

### 3. Tạo task chạy bot:
- Vào tab "Tasks" trên Python Anywhere
- Tạo task mới với command: `python3.10 /home/yourusername/path/to/main.py`
- Hoặc chạy trong console: `python3.10 main.py`

## Sử dụng

### Đăng nhập Admin:
```
/chaybot bevis
```

### Tạo key cho user:
```
/taokey @username 1d mykey123
```

### Kích hoạt bot cho group:
```
/activegroup @groupname
```

### Sử dụng tools:
```
/toolv1
/toolv2
/toolv3
/toolv4
/toolmd5
```

## Cấu trúc file

- `main.py`: File chính chứa logic bot
- `admin_functions.py`: Các chức năng admin
- `bot_data.json`: File lưu trữ dữ liệu (tự động tạo)
- `requirements.txt`: Dependencies Python
- `README.md`: Hướng dẫn sử dụng

## Lưu ý

- Bot sử dụng file JSON để lưu trữ dữ liệu
- Đảm bảo bot có quyền ghi file trong thư mục
- Token bot phải được cấu hình đúng
- Để chạy 24/7 trên Python Anywhere, cần tài khoản trả phí

## Bảng giá mặc định

- 1 ngày: 30,000 VNĐ
- 3 ngày: 50,000 VNĐ  
- 1 tuần: 70,000 VNĐ
- 2 tuần: 100,000 VNĐ
- 1 tháng: 300,000 VNĐ

## Hỗ trợ

Bot hỗ trợ tiếng Việt và có giao diện thân thiện với emoji và markdown formatting.