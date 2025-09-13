# Video Transcription Service - Quick Start Guide

## Triển khai nhanh lên Render

### Bước 1: Chuẩn bị code
```bash
# Đảm bảo có đầy đủ các file:
# - main.py
# - requirements.txt
# - Procfile
# - templates/index.html
# - static/css/style.css
# - static/js/script.js
```

### Bước 2: Push lên GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

### Bước 3: Tạo Render Service
1. Vào https://render.com
2. New → Web Service
3. Connect GitHub repo
4. Cấu hình:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Python Version:** 3.11

### Bước 4: Environment Variables
```
UPLOAD_DIR=uploads
OUTPUT_DIR=outputs
MAX_FILE_SIZE=500MB
ALLOWED_EXTENSIONS=mp4,mov,avi,mkv,wmv,flv,webm
CLEANUP_INTERVAL=3600
```

### Bước 5: Deploy
Click "Create Web Service" và chờ build xong.

## Test local

```bash
# Cài đặt dependencies
pip install -r requirements.txt

# Chạy server
python main.py

# Truy cập: http://localhost:8000
```

## Troubleshooting

**Build failed:**
- Kiểm tra Python version (3.11+)
- Đảm bảo requirements.txt đúng format

**App crashed:**
- Kiểm tra logs trong Render dashboard
- Đảm bảo PORT environment variable

**Upload failed:**
- Kiểm tra file size < 500MB
- Kiểm tra file format được hỗ trợ

**Transcription slow:**
- Sử dụng model nhỏ hơn (tiny/base)
- Giảm kích thước video
