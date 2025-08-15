# 🐳 多階段建置 Dockerfile
# 階段一：建置階段
FROM python:3.11-slim as builder

# 設定工作目錄
WORKDIR /app

# 複製相依套件檔案
COPY requirements.txt .

# 安裝相依套件到虛擬環境
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 階段二：執行階段
FROM python:3.11-slim

# 建立非 root 使用者
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 設定工作目錄
WORKDIR /app

# 從建置階段複製虛擬環境
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 複製應用程式代碼
COPY . .

# 設定權限
RUN chown -R appuser:appuser /app
USER appuser

# 暴露 port
EXPOSE 5000

# 健康檢查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1

# 啟動命令
CMD ["python", "deployment_app.py"]


