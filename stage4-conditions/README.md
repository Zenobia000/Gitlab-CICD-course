# 🎯 Stage 4: 條件執行和分支策略

掌握 GitLab CI/CD 中最強大的功能之一：智能的條件執行和分支策略管理。

## 📚 學習目標

在這個階段，你將學會：

1. **複雜的條件執行**
   - 使用 `only` 和 `except` 精確控制 Job 執行
   - 正規表示式分支匹配
   - 合併請求專用的 Pipeline

2. **分支策略設計**
   - 主分支、開發分支、功能分支的不同處理
   - Hotfix 分支的緊急處理流程
   - Review Apps 的自動部署和清理

3. **智能觸發機制**
   - 手動觸發重要部署
   - 定時任務和維護作業
   - 環境變數條件覆蓋

4. **企業級功能開關**
   - 基於分支的功能開關策略
   - 環境特定的功能控制
   - 動態配置管理

## 📁 檔案說明

| 檔案名稱 | 用途 |
|---------|------|
| `.gitlab-ci.yml.example` | 完整的條件執行和分支策略配置 |
| `feature_app.py` | 功能分支和條件執行應用程式 |
| `test_feature_app.py` | 完整的測試套件 |
| `requirements.txt` | Python 依賴清單 |
| `local_test.bat` | Windows 本地測試腳本 |
| `local_test.sh` | Linux/Mac 本地測試腳本 |
| `README.md` | 本說明檔案 |

## 🚀 如何使用

### 步驟 1: 本地測試

**Windows 用戶：**
```cmd
cd stage4-conditions
local_test.bat
```

**Linux/Mac 用戶：**
```bash
cd stage4-conditions
./local_test.sh
```

### 步驟 2: GitLab 部署

1. 複製配置檔案到根目錄：
   ```cmd
   # Windows
   copy stage4-conditions\.gitlab-ci.yml.example .gitlab-ci.yml
   
   # Linux/Mac
   cp stage4-conditions/.gitlab-ci.yml.example .gitlab-ci.yml
   ```

2. 建立不同分支進行測試：
   ```bash
   # 建立功能分支
   git checkout -b feature/awesome-feature
   git add .
   git commit -m "feat: 新功能開發"
   git push origin feature/awesome-feature
   
   # 建立開發分支
   git checkout -b develop
   git push origin develop
   
   # 建立修復分支
   git checkout -b hotfix/critical-fix
   git push origin hotfix/critical-fix
   ```

## 🎓 關鍵概念解析

### 🌿 分支策略架構

```
main (生產分支)
├── 完整測試流程
├── 自動部署到 staging
└── 手動部署到 production

develop (開發分支)  
├── 開發環境測試
├── 實驗功能啟用
└── 自動部署到 development

feature/* (功能分支)
├── 功能特定測試
├── 自動建立 Review App
└── 合併請求時自動觸發

hotfix/* (修復分支)
├── 緊急修復流程
├── 快速測試
└── 緊急部署到 production
```

### 🎛️ 條件執行語法

#### 基本條件控制
```yaml
deploy_production:
  script: echo "部署到生產環境"
  only:
    - main          # 只在 main 分支執行
  when: manual      # 需要手動觸發

deploy_staging:
  script: echo "部署到測試環境"
  except:
    - schedules     # 排除定時執行
```

#### 正規表示式匹配
```yaml
feature_tests:
  script: echo "功能測試"
  only:
    - /^feature\/.*$/   # 匹配所有 feature/ 開頭的分支

hotfix_deploy:
  script: echo "緊急部署"
  only:
    - /^hotfix\/.*$/    # 匹配所有 hotfix/ 開頭的分支
```

#### 合併請求處理
```yaml
review_app:
  script: echo "建立 Review App"
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    on_stop: stop_review_app
  only:
    - merge_requests

stop_review_app:
  script: echo "停止 Review App"
  environment:
    name: review/$CI_COMMIT_REF_SLUG
    action: stop
  when: manual
  only:
    - merge_requests
```

### 🏢 企業級分支策略

#### Git Flow 整合
```yaml
# 適用於大型團隊的分支策略
stages:
  - validate       # 分支驗證
  - build         # 條件建置
  - test          # 分層測試
  - security      # 條件安全檢查
  - deploy        # 環境特定部署
  - cleanup       # 資源清理
```

#### 功能開關策略
```python
# 基於分支的功能開關
mode_flags = {
    'main': {
        'enable_debug': False,
        'enable_experimental': False,
    },
    'develop': {
        'enable_debug': True,
        'enable_experimental': True,
    },
    'feature': {
        'enable_debug': True,
        'enable_experimental': True,
    }
}
```

## 🧪 應用程式功能詳解

### FeatureApp 類別
- **多模式支援**：development、feature、staging、production、hotfix
- **動態功能開關**：基於分支類型和環境變數
- **智能分支策略**：自動識別分支類型並應用相應策略

### BranchStrategy 類別
- **分支類型識別**：main、develop、feature、hotfix、release
- **部署策略生成**：根據分支類型決定部署目標
- **測試策略調整**：不同分支有不同的測試要求

### FeatureFlag 類別
- **分層功能控制**：基礎設定 + 模式設定 + 環境變數覆蓋
- **即時功能切換**：支援運行時功能開關
- **安全預設值**：生產環境預設關閉實驗功能

## 🔍 實際使用場景

### 場景一：功能分支開發
```bash
# 建立功能分支
git checkout -b feature/payment-integration

# 推送觸發 Pipeline
git push origin feature/payment-integration
# → 自動執行：功能測試 + Review App 部署
```

### 場景二：緊急修復
```bash
# 建立修復分支
git checkout -b hotfix/security-vulnerability

# 推送觸發緊急流程
git push origin hotfix/security-vulnerability
# → 自動執行：快速測試 + 緊急部署準備
```

### 場景三：合併請求
```bash
# 建立合併請求到 develop
# → 自動觸發：完整測試 + Review App
# → 手動清理：Review App 停止
```

## ✅ 完成檢查清單

學完這個階段後，你應該能夠：

- [ ] 設計複雜的條件執行策略
- [ ] 實作企業級分支管理流程
- [ ] 建立自動化的 Review Apps
- [ ] 管理環境特定的功能開關
- [ ] 設計緊急修復的快速部署流程
- [ ] 整合合併請求自動化處理
- [ ] 實作定時任務和維護作業
- [ ] 掌握正規表示式分支匹配

## 🚀 下一步

完成這個階段後，你可以進入：
**Stage 5: 快取和 Artifacts 進階** - 學習大型專案的效能優化

---

**🎉 恭喜！你現在已經掌握了 GitLab CI/CD 的高級流程控制技能！**
