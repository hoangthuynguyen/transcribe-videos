#!/bin/bash

# Script kiểm tra các file cần thiết cho Video Transcription Service
echo "🔍 Kiểm tra các file cần thiết..."
echo "=================================="

# Danh sách file cần kiểm tra
files=(
    "main.py"
    "requirements.txt"
    "Procfile"
    "Dockerfile"
    "docker-compose.yml"
    "render.yaml"
    "build.sh"
    "setup.sh"
    "test_api.py"
    "README.md"
    "DEPLOYMENT.md"
    "PROJECT_SUMMARY.md"
    ".gitignore"
    "env.example"
    "templates/index.html"
    "static/css/style.css"
    "static/js/script.js"
)

# Kiểm tra từng file
missing_files=()
existing_files=()

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
        existing_files+=("$file")
    else
        echo "❌ $file - THIẾU!"
        missing_files+=("$file")
    fi
done

echo ""
echo "=================================="
echo "📊 Kết quả kiểm tra:"
echo "✅ Có: ${#existing_files[@]} files"
echo "❌ Thiếu: ${#missing_files[@]} files"

if [ ${#missing_files[@]} -eq 0 ]; then
    echo ""
    echo "🎉 TẤT CẢ FILE ĐỀU CÓ ĐẦY ĐỦ!"
    echo "Dự án đã sẵn sàng để deploy!"
else
    echo ""
    echo "⚠️  Các file bị thiếu:"
    for file in "${missing_files[@]}"; do
        echo "   - $file"
    done
fi

echo ""
echo "📁 Cấu trúc thư mục hiện tại:"
tree -I '__pycache__|*.pyc|venv|.git' 2>/dev/null || find . -type f -name "*.py" -o -name "*.html" -o -name "*.css" -o -name "*.js" -o -name "*.md" -o -name "*.txt" -o -name "*.yml" -o -name "*.yaml" -o -name "Dockerfile" -o -name "Procfile" | sort
