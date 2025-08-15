# 🐳 Stage 5 - 多階段 Docker 建置範例
# 學習目標：展示 Docker 快取策略和多階段建置最佳化

# ==========================================
# 階段 1: 基底環境 (cache-friendly base)
# ==========================================
FROM python:3.11-slim as base

# 設定標籤用於快取管理
LABEL stage="base"
LABEL cache-version="v1"

# 安裝系統依賴 (很少變更，適合快取)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 建立應用使用者 (安全最佳實踐)
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 設定工作目錄
WORKDIR /app

# ==========================================
# 階段 2: 依賴安裝 (dependency stage)
# ==========================================
FROM base as dependencies

LABEL stage="dependencies"

# 升級 pip (快取友好)
RUN python -m pip install --upgrade pip

# 首先複製 requirements.txt (利用 Docker 層快取)
COPY requirements.txt .

# 安裝 Python 依賴到快取層
RUN pip install --no-cache-dir --user -r requirements.txt

# 建立 wheels 快取 (加速後續建置)
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# ==========================================
# 階段 3: 建置階段 (build stage)
# ==========================================
FROM dependencies as builder

LABEL stage="builder"

# 複製來源程式碼 (放在後面以利用前面的快取層)
COPY . .

# 設定建置環境變數
ENV PYTHONPATH=/app
ENV BUILD_OPTIMIZATION=true
ENV ENABLE_PARALLEL_BUILD=true

# 執行建置 (使用我們的建置應用程式)
RUN python build_app.py --module all --parallel --cache-dir /app/.cache

# 建立最佳化的輸出
RUN mkdir -p /output && \
    cp -r build/* /output/ 2>/dev/null || true && \
    cp -r dist/* /output/ 2>/dev/null || true

# ==========================================
# 階段 4: 生產環境 (production stage)
# ==========================================
FROM python:3.11-slim as production

LABEL stage="production"
LABEL maintainer="cicd-learning@example.com"
LABEL version="5.0.0"

# 只安裝生產環境必要的系統套件
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 建立應用使用者
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 設定工作目錄
WORKDIR /app

# 從依賴階段複製已安裝的 Python 套件
COPY --from=dependencies /root/.local /home/appuser/.local

# 從建置階段複製建置產出物
COPY --from=builder /output ./build
COPY --from=builder /app/build_app.py .

# 複製應用程式檔案
COPY --chown=appuser:appuser build_app.py .
COPY --chown=appuser:appuser requirements.txt .

# 設定環境變數
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=build_app.py
ENV FLASK_ENV=production

# 建立必要目錄
RUN mkdir -p /app/.cache /app/logs && \
    chown -R appuser:appuser /app

# 切換到非 root 使用者
USER appuser

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# 暴露連接埠
EXPOSE 5000

# 預設命令
CMD ["python", "build_app.py", "--deploy", "--warm-cache"]

# ==========================================
# 階段 5: 開發環境 (development stage)
# ==========================================
FROM dependencies as development

LABEL stage="development"

# 安裝開發工具
RUN pip install --no-cache-dir --user \
    pytest \
    pytest-cov \
    black \
    flake8 \
    ipython

# 複製來源程式碼
COPY . .

# 設定開發環境變數
ENV FLASK_ENV=development
ENV FLASK_DEBUG=1
ENV PYTHONPATH=/app

# 建立開發使用者
USER appuser

# 開發環境預設命令
CMD ["python", "build_app.py", "--module", "all", "--stats"]

# ==========================================
# 階段 6: 測試環境 (testing stage)
# ==========================================
FROM development as testing

LABEL stage="testing"

# 執行測試和程式碼檢查
RUN python -m pytest test_build_app.py -v --cov=. --cov-report=html --cov-report=xml

# 程式碼品質檢查
RUN python -m flake8 build_app.py --max-line-length=88
RUN python -m black --check build_app.py

# 建置應用程式進行測試
RUN python build_app.py --module all --incremental --cache-dir /app/.cache

# 測試完成指示
RUN echo "🧪 All tests passed successfully"

