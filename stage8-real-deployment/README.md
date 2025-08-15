# 🚀 Stage 8 - 真實世界部署流程

## 📋 學習目標

掌握企業級 Docker 部署的完整流程，包括：
- **完整的 CI/CD Pipeline** 設計
- **Docker Image 建置和推送** 到 Registry
- **SSH 遠端部署** 到實體伺服器
- **零停機部署** (滾動更新)
- **健康檢查和自動回滾**
- **生產環境安全控制**

## 🌍 真實部署流程概述

```
📝 程式碼變更
    ↓
🧪 自動化測試
    ↓
🏗️ 建置 Docker Image
    ↓
📦 推送到 Registry
    ↓
🚀 部署到測試環境
    ↓
🔍 健康檢查
    ↓
🌟 部署到生產環境 (手動觸發)
    ↓
🔄 監控和回滾機制
```

## 🐳 Docker 部署架構

### **建置階段**
```yaml
# 建置 Docker Image
docker build -t myapp:${CI_COMMIT_SHA} .

# 推送到 Registry  
docker push registry.company.com/myapp:${CI_COMMIT_SHA}
```

### **部署階段**
```yaml
# SSH 到目標伺服器
ssh deployer@production-server

# 拉取新版本
docker pull registry.company.com/myapp:${CI_COMMIT_SHA}

# 零停機部署
docker run -d --name myapp-new -p 8081:5000 myapp:${CI_COMMIT_SHA}
# 健康檢查通過後切換流量
# 停止舊容器
```

## 📁 檔案結構

```
stage8-real-deployment/
├── .gitlab-ci.yml.example     # 完整部署 Pipeline
├── Dockerfile                 # 多階段建置配置
├── deployment_app.py          # 企業級 Web 應用
├── test_deployment_app.py     # 完整測試套件
├── requirements.txt           # 生產級相依套件
├── local_test.bat            # Windows 本地測試
├── local_test.sh             # Linux/Mac 本地測試
└── README.md                 # 本文檔
```

## 🔧 GitLab CI Pipeline 階段

### **1. 測試階段 (test)**
```yaml
test_application:
  stage: test
  script:
    - python -m pytest tests/ -v --cov=app
    - flake8 . --max-line-length=120
```

### **2. 建置階段 (build)**
```yaml
build_docker_image:
  stage: build
  script:
    - docker build -t $DOCKER_IMAGE_NAME:$DOCKER_TAG .
    - docker tag $DOCKER_IMAGE_NAME:$DOCKER_TAG $CI_REGISTRY_IMAGE:$DOCKER_TAG
```

### **3. Registry 階段 (registry)**
```yaml
push_to_registry:
  stage: registry
  script:
    - docker push $CI_REGISTRY_IMAGE:$DOCKER_TAG
    - docker push $CI_REGISTRY_IMAGE:latest
```

### **4. 部署階段 (deploy)**
```yaml
deploy_staging:
  stage: deploy
  script:
    - ssh $DEPLOY_USER@$STAGING_SERVER "deploy_script.sh"
  environment:
    name: staging
    url: https://staging-app.company.com

deploy_production:
  stage: deploy
  script:
    - ssh $DEPLOY_USER@$PRODUCTION_SERVER "deploy_script.sh"
  environment:
    name: production
    url: https://app.company.com
  when: manual  # 手動觸發
```

## 🏥 健康檢查機制

### **Docker 健康檢查**
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1
```

### **應用程式健康檢查**
```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'checks': {
            'database': 'ok',
            'memory': 'ok', 
            'disk': 'ok'
        }
    })
```

## 🔐 安全和權限控制

### **SSH Key 管理**
```yaml
variables:
  SSH_PRIVATE_KEY: $SSH_DEPLOY_KEY  # GitLab CI 變數
  
before_script:
  - eval $(ssh-agent -s)
  - echo "$SSH_PRIVATE_KEY" | tr -d '\r' | ssh-add -
```

### **Registry 認證**
```yaml
before_script:
  - echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER --password-stdin $CI_REGISTRY
```

### **環境隔離**
```yaml
# 測試環境：自動部署
deploy_staging:
  only:
    - main
    - develop

# 生產環境：手動控制
deploy_production:
  when: manual
  only:
    - main  # 只允許從 main 分支部署
```

## ⚡ 零停機部署流程

### **滾動更新策略**
```bash
# 1. 啟動新容器 (不同 port)
docker run -d --name myapp-new -p 8081:5000 myapp:new-version

# 2. 健康檢查
curl -f http://localhost:8081/health

# 3. 切換流量 (更新 Load Balancer)
nginx -s reload

# 4. 停止舊容器
docker stop myapp-old
docker rm myapp-old

# 5. 重新命名新容器
docker rename myapp-new myapp-prod
```

## 📊 監控和指標

### **應用程式指標**
```python
@app.route('/api/metrics')
def app_metrics():
    return jsonify({
        'uptime_seconds': uptime,
        'memory_usage_mb': memory_usage,
        'cpu_usage_percent': cpu_usage,
        'request_count': request_count,
        'error_count': error_count
    })
```

### **部署追蹤**
```yaml
environment:
  name: production
  url: https://app.company.com
  deployment_tier: production
```

## 🔄 回滾機制

### **自動回滾**
```yaml
rollback_production:
  stage: deploy
  script:
    - ssh $DEPLOY_USER@$PRODUCTION_SERVER "rollback_to_previous.sh"
  environment:
    name: production
    action: stop
  when: manual
```

### **版本管理**
```bash
# 保留多個版本的 Docker Image
myapp:v1.2.3
myapp:v1.2.2  # 回滾目標
myapp:latest
```

## 🧪 本地測試

### **Windows**
```cmd
# 執行完整測試流程
local_test.bat

# 包含：
# - 單元測試
# - 程式碼品質檢查  
# - Docker 容器測試
# - 本地開發伺服器啟動
```

### **Linux/Mac**
```bash
# 執行完整測試流程
chmod +x local_test.sh
./local_test.sh
```

## 🌐 API 端點

| 端點 | 用途 | 說明 |
|------|------|------|
| `/` | 首頁 | 應用程式資訊展示 |
| `/health` | 健康檢查 | Docker 和 Load Balancer 使用 |
| `/api/status` | 系統狀態 | 詳細系統資訊 |
| `/api/version` | 版本資訊 | Git 和建置資訊 |
| `/api/metrics` | 應用程式指標 | 監控數據 |
| `/api/test` | 測試端點 | 僅非生產環境可用 |

## 🏢 企業級最佳實務

### **1. 多環境管理**
```yaml
# 開發環境
ENVIRONMENT=development
DATABASE_URL=sqlite:///dev.db

# 測試環境  
ENVIRONMENT=staging
DATABASE_URL=postgresql://staging-db:5432/myapp

# 生產環境
ENVIRONMENT=production
DATABASE_URL=postgresql://prod-db:5432/myapp
```

### **2. 配置管理**
```python
# 環境變數驅動配置
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['DATABASE_URL'] = os.environ.get('DATABASE_URL')
app.config['ENVIRONMENT'] = os.environ.get('ENVIRONMENT', 'development')
```

### **3. 日誌和監控**
```python
import logging
from pythonjsonlogger import jsonlogger

# 結構化日誌
logger = logging.getLogger()
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

## 🎯 學習成果

完成本階段後，你將掌握：

✅ **完整的 Docker 部署流程**  
✅ **企業級 CI/CD Pipeline 設計**  
✅ **SSH 遠端部署自動化**  
✅ **零停機部署策略**  
✅ **健康檢查和監控機制**  
✅ **生產環境安全控制**  
✅ **回滾和版本管理**  
✅ **多環境配置管理**  

## 🚀 下一步

- 學習 **Kubernetes 部署** (容器編排)
- 掌握 **Helm Charts** (Kubernetes 套件管理)
- 了解 **Service Mesh** (微服務網路)
- 實作 **GitOps** 工作流程

---

**🎉 恭喜！你已經掌握了企業級 Docker 部署的核心技能！**

