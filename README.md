# Video Transcription Service

Một dịch vụ web tự động phiên âm video sử dụng OpenAI Whisper, được xây dựng với FastAPI và triển khai trên Render.

## Tính năng

- ✅ Upload nhiều file video cùng lúc
- ✅ Hỗ trợ nhiều định dạng video (MP4, MOV, AVI, MKV, WMV, FLV, WebM)
- ✅ Giao diện web trực quan và dễ sử dụng
- ✅ Thanh tiến trình real-time
- ✅ Tải xuống file phiên âm (.txt)
- ✅ Xử lý bất đồng bộ để tránh nghẽn server
- ✅ Tự động dọn dẹp file tạm
- ✅ API RESTful đầy đủ

## Cấu trúc dự án

```
Transcribe Videos/
├── main.py                 # Backend API chính
├── requirements.txt        # Dependencies Python
├── Dockerfile             # Container configuration
├── docker-compose.yml     # Docker Compose setup
├── Procfile              # Render deployment
├── render.yaml           # Render configuration
├── build.sh              # Build script
├── env.example           # Environment variables example
├── templates/
│   └── index.html        # Frontend HTML
└── static/
    ├── css/
    │   └── style.css     # CSS styles
    └── js/
        └── script.js     # JavaScript functionality
```

## Cài đặt và chạy local

### 1. Chuẩn bị môi trường

```bash
# Clone hoặc tải dự án
cd "Transcribe Videos"

# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
# Trên Windows:
venv\Scripts\activate
# Trên macOS/Linux:
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Cài đặt FFmpeg

**Windows:**
- Tải FFmpeg từ https://ffmpeg.org/download.html
- Giải nén và thêm vào PATH

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

### 3. Chạy ứng dụng

```bash
# Chạy server development
python main.py

# Hoặc sử dụng uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Truy cập: http://localhost:8000

## Triển khai lên Render

### 1. Chuẩn bị repository

```bash
# Khởi tạo git repository
git init
git add .
git commit -m "Initial commit"

# Push lên GitHub/GitLab
git remote add origin <your-repo-url>
git push -u origin main
```

### 2. Tạo service trên Render

1. Đăng nhập vào [Render](https://render.com)
2. Click "New +" → "Web Service"
3. Connect repository của bạn
4. Cấu hình service:

**Basic Settings:**
- **Name:** video-transcription-service
- **Environment:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

**Advanced Settings:**
- **Python Version:** 3.11
- **Instance Type:** Starter (hoặc cao hơn tùy nhu cầu)

### 3. Environment Variables

Thêm các biến môi trường sau trong Render dashboard:

```
UPLOAD_DIR=uploads
OUTPUT_DIR=outputs
MAX_FILE_SIZE=500MB
ALLOWED_EXTENSIONS=mp4,mov,avi,mkv,wmv,flv,webm
CLEANUP_INTERVAL=3600
```

### 4. Deploy

Click "Create Web Service" và chờ quá trình build hoàn tất.

## Sử dụng dịch vụ

### 1. Upload video

1. Truy cập giao diện web
2. Chọn model Whisper (tiny, base, small, medium, large)
3. Drag & drop hoặc click để chọn file video
4. Click "Upload Videos"

### 2. Theo dõi tiến trình

- Thanh tiến trình sẽ hiển thị % hoàn thành
- Thông báo trạng thái sẽ cập nhật real-time
- Có thể upload nhiều file cùng lúc

### 3. Tải xuống kết quả

- Sau khi hoàn thành, click "Download" để tải file .txt
- File sẽ có tên: `[tên_video]_transcription.txt`

## API Endpoints

### Upload videos
```
POST /upload
Content-Type: multipart/form-data

Parameters:
- files: List of video files
- model_size: "tiny" | "base" | "small" | "medium" | "large"

Response:
{
  "message": "Files uploaded successfully",
  "task_ids": ["uuid1", "uuid2", ...]
}
```

### Check status
```
GET /status/{task_id}

Response:
{
  "task_id": "uuid",
  "status": "processing" | "completed" | "error",
  "progress": 0-100,
  "message": "Status message",
  "result_files": ["filename.txt"]
}
```

### Download file
```
GET /download/{filename}

Response: File download
```

### Get all tasks
```
GET /tasks

Response:
{
  "task_id1": {...},
  "task_id2": {...}
}
```

## Troubleshooting

### Lỗi thường gặp

**1. "Failed to load Whisper model"**
- Kiểm tra kết nối internet để tải model
- Đảm bảo có đủ RAM (ít nhất 2GB cho model base)

**2. "File too large"**
- Giảm kích thước file hoặc tăng MAX_FILE_SIZE
- Render Starter plan có giới hạn 512MB

**3. "No valid video files"**
- Kiểm tra định dạng file có được hỗ trợ không
- Đảm bảo file không bị hỏng

**4. Transcription chậm**
- Sử dụng model nhỏ hơn (tiny, base)
- Giảm độ phân giải video trước khi upload

### Performance Tips

1. **Model Selection:**
   - `tiny`: Nhanh nhất, độ chính xác thấp
   - `base`: Cân bằng tốt (khuyến nghị)
   - `small`: Chính xác hơn, chậm hơn
   - `medium`: Rất chính xác, chậm
   - `large`: Chính xác nhất, rất chậm

2. **File Optimization:**
   - Nén video trước khi upload
   - Cắt video dài thành các đoạn ngắn
   - Sử dụng định dạng MP4 để tối ưu

3. **Server Resources:**
   - Render Starter: Phù hợp cho test
   - Render Standard: Phù hợp cho production
   - Render Pro: Cho workload lớn

## Bảo mật và Production

### Security Considerations

1. **File Upload:**
   - Validate file types và sizes
   - Scan malware nếu cần
   - Rate limiting cho upload

2. **API Security:**
   - Thêm authentication nếu cần
   - CORS configuration
   - Input validation

3. **Data Privacy:**
   - Không lưu trữ video lâu dài
   - Encrypt sensitive data
   - GDPR compliance

### Production Deployment

1. **Environment:**
   ```bash
   # Production environment variables
   ENVIRONMENT=production
   LOG_LEVEL=WARNING
   WORKERS=4
   ```

2. **Monitoring:**
   - Setup logging
   - Monitor resource usage
   - Error tracking (Sentry)

3. **Scaling:**
   - Load balancer
   - Multiple instances
   - Database cho task tracking

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.

## Support

Nếu gặp vấn đề, hãy tạo issue trên GitHub repository hoặc liên hệ qua email.

---

**Lưu ý:** Dịch vụ này sử dụng OpenAI Whisper để phiên âm video. Đảm bảo tuân thủ các điều khoản sử dụng của OpenAI và các quy định về bản quyền nội dung.
