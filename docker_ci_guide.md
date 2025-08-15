# 🐳 **GitLab CI/CD Docker 配置完整指南**

基於你的 `.gitlab-ci.yml.example` 進行詳細解析

## 🎯 **你的問題：如何使用特定 Docker image 做為測試容器**

我已經為你的 CI/CD 配置添加了完整的 Docker 支援！以下是詳細說明：

## 📋 **已添加的 Docker 配置**

### 1. **🌍 全域 Docker 配置**

```yaml
# 🐳 全域 Docker 配置
image: python:3.11-slim  # 預設使用的 Docker image

# 🔧 全域變數
variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"
  PYTHONPATH: "$CI_PROJECT_DIR"
  DOCKER_DRIVER: overlay2

# 📦 全域快取配置
cache:
  paths:
    - .cache/pip/
    - venv/
```

**說明：**
- `image`: 所有 job 預設使用 `python:3.11-slim`
- `variables`: 設定環境變數，提升效能
- `cache`: 快取 pip 和虛擬環境，加速建置

### 2. **📋 準備階段 - 指定特定 Image**

```yaml
install_dependencies:
  stage: prepare
  image: python:3.11-slim  # 明確指定 Python image
  before_script:
    - apt-get update -qq && apt-get install -y -qq git curl
  script:
    - echo "📦 安裝相依套件（Docker 環境）..."
    - python3 -m pip install --upgrade pip
    - pip install -r stage2-multi-jobs/requirements.txt
  artifacts:
    paths:
      - .cache/pip/
    expire_in: 1 hour
```

**重點：**
- `before_script`: 安裝系統依賴
- `artifacts`: 保存建置結果供後續 job 使用

### 3. **🧪 測試階段 - 多種 Docker 配置**

#### **基本單元測試**
```yaml
unit_tests:
  stage: test
  image: python:3.11-slim
  before_script:
    - apt-get update -qq && apt-get install -y -qq git
    - pip install -r stage2-multi-jobs/requirements.txt
  script:
    - echo "🧪 執行單元測試（Docker 環境）..."
    - cd stage2-multi-jobs
    - python3 -m pytest test_app.py -v --cov=app --cov-report=term
```

#### **包含服務的整合測試**
```yaml
integration_tests:
  stage: test
  image: python:3.11-slim
  services:
    - name: redis:7-alpine
      alias: redis-test
  variables:
    REDIS_URL: "redis://redis-test:6379"
  script:
    - # 整合測試腳本
```

#### **多版本 Python 測試**
```yaml
test_python_versions:
  stage: test
  parallel:
    matrix:
      - PYTHON_VERSION: ["3.9", "3.10", "3.11", "3.12"]
  image: python:${PYTHON_VERSION}-slim
  script:
    - echo "🐍 測試 Python ${PYTHON_VERSION}..."
```

### 4. **🚀 部署階段 - 輕量級 Image**

```yaml
deploy_staging:
  stage: deploy
  image: alpine:latest  # 輕量級 image 用於部署
  before_script:
    - apk add --no-cache curl bash
  environment:
    name: staging
    url: https://staging.example.com
```

### 5. **🐳 Docker 建置範例**

```yaml
build_docker_image:
  stage: build
  image: docker:24-dind
  services:
    - docker:24-dind
  variables:
    DOCKER_TLS_CERTDIR: "/certs"
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA .
```

## 🎯 **Docker Image 選擇指南**

### **Python 開發專用**

| Image | 大小 | 用途 | 推薦情境 |
|-------|------|------|----------|
| `python:3.11-slim` | ~100MB | 基礎 Python 環境 | 一般開發、測試 |
| `python:3.11` | ~800MB | 完整 Python 環境 | 需要編譯工具 |
| `python:3.11-alpine` | ~50MB | 最小化環境 | 輕量化需求 |

### **測試專用**

| Image | 特色 | 適用測試 |
|-------|------|----------|
| `python:3.11-slim` | 平衡大小和功能 | 單元測試、整合測試 |
| `ubuntu:22.04` | 完整 Linux 環境 | 系統測試 |
| `node:18-slim` | Node.js 環境 | 前端測試 |

### **部署專用**

| Image | 特色 | 適用場景 |
|-------|------|----------|
| `alpine:latest` | 最小化（~5MB） | 簡單部署腳本 |
| `ubuntu:22.04` | 通用 Linux | 複雜部署流程 |
| `docker:dind` | Docker-in-Docker | 容器建置 |

## 🛠️ **進階 Docker 配置範例**

### **1. 使用多個服務容器**

```yaml
complex_integration_test:
  stage: test
  image: python:3.11-slim
  services:
    - name: postgres:15
      alias: postgres-db
    - name: redis:7-alpine
      alias: redis-cache
    - name: elasticsearch:8.8.0
      alias: elasticsearch
  variables:
    POSTGRES_DB: testdb
    POSTGRES_USER: testuser
    POSTGRES_PASSWORD: testpass
    DATABASE_URL: "postgresql://testuser:testpass@postgres-db:5432/testdb"
    REDIS_URL: "redis://redis-cache:6379"
    ELASTICSEARCH_URL: "http://elasticsearch:9200"
  script:
    - # 複雜的整合測試
```

### **2. 自定義 Docker Image**

```yaml
custom_image_test:
  stage: test
  image: 
    name: my-custom-registry/python-test:latest
    entrypoint: [""]
  script:
    - # 使用自定義 image 測試
```

### **3. 條件性 Docker 配置**

```yaml
conditional_docker_test:
  stage: test
  image: 
    name: python:3.11-slim
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
      variables:
        TEST_MODE: "fast"
    - if: $CI_COMMIT_BRANCH == "main"
      variables:
        TEST_MODE: "full"
  script:
    - |
      if [ "$TEST_MODE" = "fast" ]; then
        pytest -m "not slow"
      else
        pytest
      fi
```

## 🚀 **立即測試你的 Docker 配置**

### **步驟 1: 提交更新的配置**

```bash
# 你的配置已經更新，直接提交即可
git add .gitlab-ci.yml
git commit -m "feat: 添加 Docker 容器支援到 CI/CD"
git push origin main
```

### **步驟 2: 觀察 Pipeline 執行**

在 GitLab 中你會看到：

```
📊 Pipeline 執行順序：
├── 🐳 prepare stage (python:3.11-slim)
│   ├── ✅ check_environment
│   └── ✅ install_dependencies (含 Docker 設定)
├── 🐳 build stage (預設 image)
│   ├── ✅ code_quality_check
│   └── ✅ security_scan
├── 🐳 test stage (python:3.11-slim)
│   ├── ✅ unit_tests (Docker 環境)
│   └── ✅ integration_tests (Docker 環境)
└── 🐳 deploy stage (alpine:latest)
    ├── ✅ deploy_staging (Docker 環境)
    └── 🔲 deploy_production (手動觸發)
```

### **步驟 3: 檢查 Docker 執行日誌**

在每個 job 的日誌中，你會看到：

```bash
🐳 Pulling docker image python:3.11-slim ...
✅ Using docker image python:3.11-slim

$ apt-get update -qq && apt-get install -y -qq git curl
$ echo "📦 安裝相依套件（Docker 環境）..."
$ python3 -m pip install --upgrade pip
$ pip install -r stage2-multi-jobs/requirements.txt
```

## 💡 **Docker 最佳實踐建議**

### ✅ **推薦做法**

1. **使用特定版本標籤**
   ```yaml
   image: python:3.11.6-slim  # 而不是 python:3.11-slim
   ```

2. **分離依賴安裝**
   ```yaml
   before_script:
     - apt-get update -qq
     - apt-get install -y -qq git curl
     - pip install -r requirements.txt
   ```

3. **善用快取**
   ```yaml
   cache:
     key: ${CI_COMMIT_REF_SLUG}
     paths:
       - .cache/pip/
       - node_modules/
   ```

### ❌ **避免做法**

1. **不要使用 `latest` 標籤**（除非特殊需求）
2. **不要在每個 job 重複安裝相同依賴**
3. **不要忽略 `before_script` 的錯誤處理**

## 🎯 **常見 Docker Image 推薦**

### **Python 專案**
```yaml
# 輕量化
image: python:3.11-alpine

# 平衡
image: python:3.11-slim  # ⭐ 推薦

# 完整功能
image: python:3.11
```

### **Node.js 專案**
```yaml
image: node:18-slim      # ⭐ 推薦
image: node:18-alpine    # 更輕量
```

### **多語言專案**
```yaml
image: ubuntu:22.04      # 通用
image: buildpack-deps:bullseye  # 建置工具齊全
```

---

## 🎉 **總結**

你的 CI/CD 現在支援：

✅ **全域 Docker 配置** - 統一環境  
✅ **特定 Image 指定** - 針對性優化  
✅ **服務容器支援** - 複雜整合測試  
✅ **多版本測試** - 相容性驗證  
✅ **快取最佳化** - 加速建置  
✅ **部署環境隔離** - 安全部署  

現在你可以享受 Docker 帶來的：
- 🎯 **一致性**：所有環境完全相同
- ⚡ **速度**：快取和並行執行
- 🔒 **隔離**：每個 job 獨立執行
- 🌍 **可移植**：任何地方都能運行

**立即推送代碼，體驗 Docker 化的 CI/CD 流程！** 🚀
