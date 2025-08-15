# 🚀 Stage 7 - 多階段部署策略 Dockerfile
# 學習目標：多階段建置、映像最佳化和生產部署

# ==========================================
# 階段 1: 基礎環境
# ==========================================
FROM python:3.11-slim as base

# 設定建置參數
ARG APP_VERSION=7.0.0
ARG BUILD_DATE
ARG VCS_REF

# 設定標籤
LABEL maintainer="cicd-learning@example.com" \
      version="$APP_VERSION" \
      description="Stage 7 - Deployment Strategies Application" \
      build-date="$BUILD_DATE" \
      vcs-ref="$VCS_REF" \
      org.opencontainers.image.title="Deployment Strategies App" \
      org.opencontainers.image.description="CI/CD Learning - Deployment Strategies" \
      org.opencontainers.image.version="$APP_VERSION" \
      org.opencontainers.image.created="$BUILD_DATE" \
      org.opencontainers.image.revision="$VCS_REF" \
      org.opencontainers.image.vendor="CI/CD Learning" \
      org.opencontainers.image.licenses="MIT"

# 安裝系統依賴
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 建立應用使用者
RUN groupadd -r app && useradd -r -g app app

# 設定工作目錄
WORKDIR /app

# ==========================================
# 階段 2: 依賴安裝
# ==========================================
FROM base as dependencies

# 安裝 Python 依賴
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ==========================================
# 階段 3: 開發環境
# ==========================================
FROM dependencies as development

# 安裝開發工具
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    black \
    flake8 \
    ipython

# 複製應用程式
COPY . .

# 設定開發環境變數
ENV FLASK_ENV=development \
    FLASK_DEBUG=1 \
    PYTHONPATH=/app \
    ENVIRONMENT=development

# 暴露開發連接埠
EXPOSE 5000

# 設定所有權
RUN chown -R app:app /app

# 切換到應用使用者
USER app

# 開發環境命令
CMD ["python", "deployment_app.py", "--start-server"]

# ==========================================
# 階段 4: 測試環境
# ==========================================
FROM development as testing

# 切換回 root 用戶安裝測試工具
USER root

# 安裝額外測試工具
RUN pip install --no-cache-dir \
    pytest-xdist \
    pytest-benchmark \
    coverage \
    bandit \
    safety

# 複製測試檔案
COPY test_deployment_app.py .

# 執行測試
RUN python -m pytest test_deployment_app.py -v \
    --cov=deployment_app \
    --cov-report=html \
    --cov-report=term

# 安全掃描
RUN bandit -r . -f json -o security_report.json || true
RUN safety check --json --output safety_report.json || true

# 切換回應用使用者
USER app

# ==========================================
# 階段 5: 建置環境
# ==========================================
FROM dependencies as builder

# 複製原始碼
COPY . .

# 建置應用 (例如：編譯、打包等)
RUN python -m compileall . && \
    find . -name "*.pyc" -exec chmod 644 {} \; && \
    find . -name "__pycache__" -type d -exec chmod 755 {} \;

# 清理不必要的檔案
RUN find . -name "*.pyc" -delete && \
    find . -name "__pycache__" -type d -exec rm -rf {} + || true && \
    rm -rf .git .pytest_cache .coverage htmlcov

# ==========================================
# 階段 6: 生產環境
# ==========================================
FROM python:3.11-slim as production

# 複製建置參數
ARG APP_VERSION=7.0.0
ARG BUILD_DATE
ARG VCS_REF

# 設定生產環境標籤
LABEL stage="production" \
      version="$APP_VERSION"

# 安裝運行時系統依賴
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    tini \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 建立應用使用者和目錄
RUN groupadd -r app && useradd -r -g app app && \
    mkdir -p /app /app/logs /app/config && \
    chown -R app:app /app

# 設定工作目錄
WORKDIR /app

# 複製 Python 依賴
COPY --from=dependencies /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/
COPY --from=dependencies /usr/local/bin/ /usr/local/bin/

# 複製應用程式
COPY --from=builder --chown=app:app /app .

# 設定生產環境變數
ENV FLASK_ENV=production \
    FLASK_DEBUG=0 \
    PYTHONPATH=/app \
    PYTHONUNBUFFERED=1 \
    ENVIRONMENT=production \
    APP_VERSION=$APP_VERSION \
    BUILD_DATE=$BUILD_DATE \
    VCS_REF=$VCS_REF

# 暴露應用連接埠
EXPOSE 5000

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# 切換到應用使用者
USER app

# 使用 tini 作為 init 進程
ENTRYPOINT ["/usr/bin/tini", "--"]

# 生產環境命令
CMD ["python", "deployment_app.py", "--start-server"]

# ==========================================
# 階段 7: 監控環境 (包含監控工具)
# ==========================================
FROM production as monitoring

USER root

# 安裝監控工具
RUN pip install --no-cache-dir \
    prometheus-client \
    opentelemetry-api \
    opentelemetry-sdk \
    opentelemetry-instrumentation-flask \
    opentelemetry-exporter-jaeger

# 添加監控配置
COPY monitoring/ /app/monitoring/

# 設定監控環境變數
ENV PROMETHEUS_ENABLED=true \
    JAEGER_ENABLED=true \
    METRICS_PORT=8000

# 暴露監控連接埠
EXPOSE 8000

USER app

# 監控環境命令
CMD ["python", "deployment_app.py", "--start-server", "--enable-monitoring"]

# ==========================================
# 階段 8: 微服務環境
# ==========================================
FROM production as microservice

USER root

# 安裝微服務工具
RUN pip install --no-cache-dir \
    consul-python \
    redis \
    celery[redis] \
    kombu

# 微服務配置
COPY microservices/ /app/microservices/

# 設定微服務環境變數
ENV SERVICE_DISCOVERY=consul \
    MESSAGE_BROKER=redis \
    DISTRIBUTED_TRACING=true

USER app

# 微服務命令
CMD ["python", "deployment_app.py", "--microservice-mode"]

# ==========================================
# 階段 9: 偵錯環境
# ==========================================
FROM development as debug

USER root

# 安裝偵錯工具
RUN pip install --no-cache-dir \
    debugpy \
    ptvsd \
    ipdb \
    memory-profiler \
    py-spy

# 設定偵錯環境變數
ENV FLASK_DEBUG=1 \
    PYTHONDEBUG=1 \
    DEBUG_PORT=5678

# 暴露偵錯連接埠
EXPOSE 5678

USER app

# 偵錯命令
CMD ["python", "-m", "debugpy", "--listen", "0.0.0.0:5678", "--wait-for-client", "deployment_app.py", "--start-server"]

# ==========================================
# 預設階段 (生產環境)
# ==========================================
FROM production as final

