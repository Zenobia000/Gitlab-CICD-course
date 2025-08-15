# 🎯 Stage 3: 環境變數和配置管理

歡迎來到第三階段！這裡你將學習企業級的配置管理、環境變數使用、快取優化和 Artifacts 管理。

## 📚 學習目標

在這個階段，你將學會：

1. **環境變數管理**
   - 全域變數和 job 層級變數
   - 環境特定的配置
   - 機密資訊的安全處理

2. **快取機制**
   - 依賴快取策略
   - 建置結果快取
   - 快取鍵值設計

3. **Artifacts 管理**
   - 跨 job 檔案傳遞
   - 建置產出物管理
   - 部署套件打包

4. **多環境配置**
   - 開發、測試、生產環境配置
   - 配置驗證和報告
   - 環境隔離策略

## 📁 檔案說明

| 檔案名稱 | 用途 |
|---------|------|
| `.gitlab-ci.yml.example` | 環境變數和快取配置範例 |
| `config_app.py` | 配置管理應用程式 |
| `test_config_app.py` | 配置系統測試 |
| `requirements.txt` | Python 依賴清單 |
| `configs/` | 環境配置檔案夾 |
| `├── development.env` | 開發環境配置 |
| `├── staging.env` | 測試環境配置 |
| `└── production.env` | 生產環境配置 |
| `local_test.bat` | Windows 本地測試腳本 |
| `local_test.sh` | Linux/Mac 本地測試腳本 |
| `README.md` | 本說明檔案 |

## 🚀 如何使用

### 步驟 1: 本地測試

**Windows 用戶：**
```cmd
cd stage3-variables
local_test.bat
```

**Linux/Mac 用戶：**
```bash
cd stage3-variables
./local_test.sh
```

### 步驟 2: GitLab 配置

#### 2.1 設定機密變數
在 GitLab 專案中：
1. 進入 Settings > CI/CD > Variables
2. 添加以下變數：

## 🔐 必須在 GitLab CI/CD Variables 中設定的變數

### 📋 測試環境 (Staging) 變數

| 變數名稱 | 範例值 | 環境範圍 | 保護 | 遮罩 | 說明 |
|---------|--------|----------|------|------|------|
| `STAGING_DATABASE_URL` | `postgresql://user:pass@staging-db:5432/db` | staging | ✅ | ✅ | 測試環境資料庫連線 |
| `STAGING_API_KEY` | `staging-api-key-12345` | staging | ✅ | ✅ | 測試環境 API 金鑰 |
| `STAGING_REDIS_URL` | `redis://staging-redis:6379/0` | staging | ✅ | ❌ | 測試環境 Redis 連線 |

### 📋 生產環境 (Production) 變數

| 變數名稱 | 範例值 | 環境範圍 | 保護 | 遮罩 | 說明 |
|---------|--------|----------|------|------|------|
| `PRODUCTION_DATABASE_URL` | `postgresql://user:pass@prod-db:5432/db` | production | ✅ | ✅ | 生產環境資料庫連線 |
| `PRODUCTION_API_KEY` | `prod-api-key-67890` | production | ✅ | ✅ | 生產環境 API 金鑰 |
| `PRODUCTION_REDIS_URL` | `redis://prod-redis:6379/0` | production | ✅ | ❌ | 生產環境 Redis 連線 |

### 📋 變數設定說明

#### 🔧 如何設定變數：
1. **環境範圍 (Environment scope)**：
   - `staging`：只在測試環境使用
   - `production`：只在生產環境使用
   - `*`：所有環境都可使用

2. **保護 (Protected)**：
   - ✅ 啟用：只有受保護的分支（如 main）可以使用
   - ❌ 停用：所有分支都可以使用

3. **遮罩 (Masked)**：
   - ✅ 啟用：在 CI 日誌中隱藏變數值
   - ❌ 停用：在 CI 日誌中顯示變數值（URL 通常不需要遮罩）

#### 💡 安全建議：
- 所有包含密碼、金鑰的變數都應設為 **保護** 和 **遮罩**
- URL 變數建議設為 **保護** 但不用 **遮罩**（因為可能包含特殊字元）
- 測試環境和生產環境的變數應分別設定不同的環境範圍

### 📋 變數在 CI/CD Pipeline 中的使用

在 `.gitlab-ci.yml.example` 中，這些變數的映射方式：

#### 測試環境 (`test_staging` job)：
```yaml
variables:
  ENVIRONMENT: "staging"
  DATABASE_URL: "$STAGING_DATABASE_URL"    # GitLab Variable → 應用程式變數
  API_KEY: "$STAGING_API_KEY"              # GitLab Variable → 應用程式變數  
  REDIS_URL: "$STAGING_REDIS_URL"          # GitLab Variable → 應用程式變數
```

#### 生產環境 (`deploy_production` job)：
```yaml
variables:
  ENVIRONMENT: "production"
  DATABASE_URL: "$PRODUCTION_DATABASE_URL"  # GitLab Variable → 應用程式變數
  API_KEY: "$PRODUCTION_API_KEY"            # GitLab Variable → 應用程式變數
  REDIS_URL: "$PRODUCTION_REDIS_URL"        # GitLab Variable → 應用程式變數
```

#### 2.2 部署配置
```cmd
# Windows
copy stage3-variables\.gitlab-ci.yml.example .gitlab-ci.yml

# Linux/Mac
cp stage3-variables/.gitlab-ci.yml.example .gitlab-ci.yml
```

### 步驟 3: 推送和觀察

```bash
git add .
git commit -m "feat: 添加 Stage 3 環境變數和配置管理"
git push origin main
```

## 🎓 關鍵概念解析

### 📊 Pipeline 架構
```
setup:   [validate_environment] [setup_cache]
   ↓
build:   [install_with_cache] [build_config]
   ↓
test:    [test_development] [test_staging]
   ↓
package: [create_package]
   ↓
deploy:  [deploy_staging] → [deploy_production] (manual)
```

### 🔧 變數層級

**1. 全域變數**
```yaml
variables:
  APP_NAME: "cicd-config-app"
  APP_VERSION: "3.0.0"
```

**2. Job 層級變數**
```yaml
job_name:
  variables:
    ENVIRONMENT: "staging"
    DEBUG: "false"
```

**3. GitLab UI 變數** (機密資訊)
- `STAGING_DATABASE_URL`, `STAGING_API_KEY`, `STAGING_REDIS_URL`
- `PRODUCTION_DATABASE_URL`, `PRODUCTION_API_KEY`, `PRODUCTION_REDIS_URL`

### 🗂️ 快取策略

**依賴快取**
```yaml
cache:
  key: "$CI_COMMIT_REF_SLUG"
  paths:
    - .pip-cache/
  policy: pull-push
```

**快取策略說明：**
- `pull-push`: 下載和上傳快取
- `pull`: 只下載快取
- `push`: 只上傳快取

### 📦 Artifacts 管理

**建置產出物**
```yaml
artifacts:
  name: "build-config-$CI_COMMIT_SHORT_SHA"
  paths:
    - .env.build
  expire_in: 1 hour
```

**跨 Job 依賴**
```yaml
dependencies:
  - build_config  # 只下載指定 job 的 artifacts
```

## 🌍 環境配置策略

### 開發環境 (development)
- 本地開發使用
- 詳細日誌和除錯資訊
- 寬鬆的安全設定

### 測試環境 (staging)
- 接近生產的測試環境
- 中等層級的日誌
- 部分生產配置

### 生產環境 (production)
- 正式服務環境
- 最少日誌和最高安全性
- 效能優化配置

## 🛡️ 機密資訊管理

### GitLab Variables 最佳實踐

1. **敏感資訊設定**
   - 資料庫密碼
   - API 金鑰
   - 第三方服務憑證

2. **變數範圍**
   - Protected: 只在受保護分支使用
   - Masked: 在日誌中隱藏

3. **環境特定變數**
   - 使用環境範圍限制
   - 避免跨環境洩露

## 🔍 應用程式功能詳解

### ConfigManager 類別
- **多環境配置載入**
- **配置驗證機制**
- **敏感資訊隱藏**

### 配置報告功能
- **JSON 格式配置報告**
- **系統資訊收集**
- **CI 環境檢測**

## 🔍 變數使用檢查清單

### 📋 所有檔案中的變數使用情況

| 檔案 | 使用的變數 | 說明 |
|------|------------|------|
| `config_app.py` | `APP_NAME`, `APP_VERSION`, `DEBUG`, `ENVIRONMENT`<br/>`DATABASE_URL`, `REDIS_URL`, `API_KEY`<br/>CI 變數：`CI_PROJECT_NAME`, `CI_COMMIT_BRANCH` 等 | 應用程式核心讀取的環境變數 |
| `.gitlab-ci.yml.example` | 全域：`APP_NAME`, `APP_VERSION`, `PYTHON_VERSION`<br/>GitLab Variables：`STAGING_*`, `PRODUCTION_*` | CI Pipeline 中使用的變數 |
| `development.env` | 所有開發環境預設值 | 開發環境配置檔案 |
| `staging.env` | 測試環境預設值 | 測試環境配置檔案 |
| `production.env` | 生產環境預設值 | 生產環境配置檔案 |
| `local_test.bat/.sh` | 本地測試用的模擬變數 | 本地測試腳本 |

### 🔐 變數映射關係

```
GitLab CI Variables          →    應用程式環境變數
├── STAGING_DATABASE_URL     →    DATABASE_URL (in staging jobs)
├── STAGING_API_KEY          →    API_KEY (in staging jobs)  
├── STAGING_REDIS_URL        →    REDIS_URL (in staging jobs)
├── PRODUCTION_DATABASE_URL  →    DATABASE_URL (in production jobs)
├── PRODUCTION_API_KEY       →    API_KEY (in production jobs)
└── PRODUCTION_REDIS_URL     →    REDIS_URL (in production jobs)
```

### ✅ 變數一致性檢查

- [x] **環境變數名稱一致**：所有檔案使用相同的變數名稱
- [x] **GitLab Variables 對應**：CI 配置正確映射 GitLab Variables
- [x] **安全性設定**：機密變數標記為 Protected 和 Masked
- [x] **環境隔離**：不同環境使用不同的變數範圍

## ✅ 完成檢查清單

學完這個階段後，你應該能夠：

- [ ] 設計多層級的變數系統
- [ ] 實作快取策略優化建置時間
- [ ] 管理 Artifacts 跨 Job 傳遞檔案
- [ ] 設定 GitLab Variables 管理機密資訊
- [ ] 建立多環境配置系統
- [ ] 實作配置驗證和報告機制
- [ ] 理解環境隔離和安全最佳實踐
- [ ] 觀察快取命中率和 Artifacts 下載
- [ ] 正確設定所有必要的 GitLab CI/CD Variables

## 🚀 下一步

完成這個階段後，你可以進入：
**Stage 4: 條件執行和分支策略** - 學習進階的流程控制

---

**🎉 恭喜！你現在已經掌握了企業級的配置管理技能！**


