# Dùng môi trường Python siêu nhẹ
FROM python:3.12-slim

# Chuyển vào thư mục /app trong container
WORKDIR /app

# Copy toàn bộ code từ Cloud Shell vào container
COPY . .

# Cài đặt thư viện
RUN pip install --no-cache-dir -r requirements.txt

# Cloud Run mặc định mở cổng 8080, nên ta phải chạy uvicorn ở cổng này
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]