# 🛡️ Stage 6 - 安全掃描和測試 Docker 映像
# 學習目標：展示容器化的安全掃描環境

# ==========================================
# 階段 1: 基底安全映像
# ==========================================
FROM python:3.11-slim as security-base

# 設定標籤
LABEL stage="security-base"
LABEL maintainer="cicd-learning@example.com"
LABEL version="6.0.0"
LABEL description="Security scanning and testing environment"

# 安裝系統安全工具和依賴
RUN apt-get update && apt-get install -y \
    # 基本工具
    curl \
    wget \
    git \
    unzip \
    # 編譯工具
    build-essential \
    gcc \
    # 網路工具
    nmap \
    netcat-traditional \
    # 安全掃描工具
    chkrootkit \
    rkhunter \
    # 清理
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 建立安全使用者
RUN groupadd -r security && useradd -r -g security security

# 設定工作目錄
WORKDIR /app

# ==========================================
# 階段 2: 安全工具安裝
# ==========================================
FROM security-base as security-tools

# 安裝 Python 安全掃描工具
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 安裝 Semgrep
RUN pip install --no-cache-dir semgrep

# 安裝 Trivy (容器掃描工具)
RUN curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin

# 安裝 OWASP ZAP CLI 工具
RUN curl -L https://github.com/zaproxy/zaproxy/releases/download/v2.14.0/ZAP_2_14_0_Linux.tar.gz \
    -o /tmp/zap.tar.gz && \
    tar -xzf /tmp/zap.tar.gz -C /opt/ && \
    ln -s /opt/ZAP_2.14.0/zap.sh /usr/local/bin/zap && \
    rm /tmp/zap.tar.gz

# 安裝 GitLeaks
RUN curl -L https://github.com/zricethezav/gitleaks/releases/download/v8.18.0/gitleaks_8.18.0_linux_x64.tar.gz \
    -o /tmp/gitleaks.tar.gz && \
    tar -xzf /tmp/gitleaks.tar.gz -C /tmp/ && \
    mv /tmp/gitleaks /usr/local/bin/ && \
    chmod +x /usr/local/bin/gitleaks && \
    rm /tmp/gitleaks.tar.gz

# 安裝 TruffleHog
RUN curl -L https://github.com/trufflesecurity/trufflehog/releases/download/v3.63.2/trufflehog_3.63.2_linux_amd64.tar.gz \
    -o /tmp/trufflehog.tar.gz && \
    tar -xzf /tmp/trufflehog.tar.gz -C /tmp/ && \
    mv /tmp/trufflehog /usr/local/bin/ && \
    chmod +x /usr/local/bin/trufflehog && \
    rm /tmp/trufflehog.tar.gz

# 建立報告目錄
RUN mkdir -p /app/reports /app/configs /app/scripts && \
    chown -R security:security /app

# ==========================================
# 階段 3: 開發和測試環境
# ==========================================
FROM security-tools as development

# 安裝開發工具
RUN pip install --no-cache-dir \
    ipython \
    jupyter \
    notebook

# 複製應用程式碼
COPY . .

# 設定開發環境變數
ENV FLASK_ENV=development
ENV FLASK_DEBUG=1
ENV PYTHONPATH=/app
ENV SECURITY_SCAN_LEVEL=high

# 建立配置檔案
RUN cat > /app/configs/security_config.yaml << 'EOF'
security:
  scan_level: high
  enable_sast: true
  enable_dast: true
  enable_secrets_scan: true
  
tools:
  bandit:
    severity: medium
    confidence: high
  semgrep:
    rules: ["p/security-audit", "p/python"]
  trivy:
    severity: ["HIGH", "CRITICAL"]
    
compliance:
  frameworks: ["gdpr", "iso27001", "pci_dss", "nist"]
  required_score: 80

reporting:
  formats: ["json", "html", "pdf"]
  output_dir: "/app/reports"
EOF

# 切換到安全使用者
USER security

# 開發環境預設命令
CMD ["python", "security_app.py", "--start-server"]

# ==========================================
# 階段 4: 安全掃描執行環境
# ==========================================
FROM security-tools as scanner

# 複製應用程式
COPY --chown=security:security . .

# 建立掃描腳本
RUN cat > /app/scripts/run_security_scan.sh << 'EOF'
#!/bin/bash
set -e

echo "🛡️ 開始安全掃描流程"

# 建立報告目錄
mkdir -p /app/reports

# 1. 機密掃描
echo "🔍 執行機密掃描..."
python security_app.py --secret-scan --output /app/reports/secrets.json

# 2. SAST 掃描
echo "🔬 執行 SAST 掃描..."
bandit -r . -f json -o /app/reports/bandit.json || true
semgrep --config=auto --json --output=/app/reports/semgrep.json . || true

# 3. 依賴掃描
echo "📦 執行依賴掃描..."
safety check --json --output /app/reports/safety.json || true
pip-audit --format=json --output=/app/reports/pip_audit.json || true

# 4. 機密檢測 (GitLeaks)
echo "🔐 執行 GitLeaks 掃描..."
gitleaks detect --source . --report-format json --report-path /app/reports/gitleaks.json || true

# 5. 程式碼品質
echo "📏 執行程式碼品質檢查..."
flake8 . --output-file=/app/reports/flake8.txt || true
pylint *.py --output-format=json > /app/reports/pylint.json || true

# 6. 合規性檢查
echo "📋 執行合規性檢查..."
python security_app.py --gdpr-check --output /app/reports/gdpr.json
python security_app.py --iso27001-check --output /app/reports/iso27001.json

echo "✅ 安全掃描完成！報告位於 /app/reports/"
EOF

RUN chmod +x /app/scripts/run_security_scan.sh

# 設定環境變數
ENV SECURITY_SCAN_LEVEL=high
ENV COMPLIANCE_FRAMEWORKS="gdpr,iso27001,pci_dss,nist"

# 切換到安全使用者
USER security

# 掃描環境預設命令
CMD ["/app/scripts/run_security_scan.sh"]

# ==========================================
# 階段 5: 測試執行環境
# ==========================================
FROM scanner as testing

# 執行所有測試
RUN python -m pytest test_security_app.py -v \
    --cov=security_app \
    --cov-report=html:/app/reports/coverage_html \
    --cov-report=xml:/app/reports/coverage.xml \
    --junit-xml=/app/reports/pytest.xml

# 測試環境命令
CMD ["python", "-m", "pytest", "test_security_app.py", "-v"]

# ==========================================
# 階段 6: 生產安全環境
# ==========================================
FROM security-base as production

# 只安裝生產必要的工具
RUN pip install --no-cache-dir flask requests psutil

# 複製應用程式
COPY --chown=security:security security_app.py .
COPY --chown=security:security requirements.txt .

# 設定生產環境變數
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1
ENV SECURITY_SCAN_LEVEL=medium

# 建立最小化的安全配置
RUN cat > security_config_prod.json << 'EOF'
{
    "security_level": "medium",
    "enable_logging": true,
    "enable_monitoring": true,
    "scan_schedule": "daily"
}
EOF

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')" || exit 1

# 暴露連接埠
EXPOSE 5000

# 切換到安全使用者
USER security

# 生產環境命令
CMD ["python", "security_app.py", "--start-server"]

# ==========================================
# 階段 7: CI/CD 整合環境
# ==========================================
FROM scanner as ci-cd

# 安裝 GitLab CI 相關工具
USER root
RUN curl -L "https://packages.gitlab.com/install/repositories/runner/gitlab-runner/script.deb.sh" | bash && \
    apt-get install -y gitlab-runner

# 建立 CI/CD 整合腳本
RUN cat > /app/scripts/ci_security_pipeline.sh << 'EOF'
#!/bin/bash
set -e

echo "🚀 CI/CD 安全流水線"

# 環境檢查
echo "📋 檢查環境..."
python --version
pip --version

# 安裝依賴
echo "📦 安裝依賴..."
pip install -r requirements.txt

# 執行安全掃描
echo "🛡️ 執行安全掃描..."
/app/scripts/run_security_scan.sh

# 執行測試
echo "🧪 執行測試..."
python -m pytest test_security_app.py -v --junit-xml=/app/reports/junit.xml

# 生成綜合報告
echo "📊 生成安全報告..."
python security_app.py --generate-dashboard --input-dir /app/reports --output /app/reports/security_dashboard.html

echo "✅ CI/CD 安全流水線完成！"
EOF

RUN chmod +x /app/scripts/ci_security_pipeline.sh

# 切換回安全使用者
USER security

# CI/CD 環境命令
CMD ["/app/scripts/ci_security_pipeline.sh"]

