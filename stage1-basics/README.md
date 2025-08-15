# 🎯 Stage 1: GitLab CI/CD 基礎入門

歡迎來到 GitLab CI/CD 的第一階段學習！這個階段將教你最基本但最重要的概念。

## 📚 學習目標

在這個階段，你將學會：

1. **基本概念理解**
   - 什麼是 Pipeline（流水線）
   - 什麼是 Stage（階段）
   - 什麼是 Job（任務）

2. **GitLab CI 語法**
   - `.gitlab-ci.yml` 檔案結構
   - 基本的 YAML 語法
   - Runner 標籤的使用

3. **環境變數**
   - GitLab 內建的 CI 變數
   - 如何在 job 中使用這些變數

## 📁 檔案說明

| 檔案名稱 | 用途 |
|---------|------|
| `.gitlab-ci.yml.example` | GitLab CI 配置範例檔案 |
| `simple_app.py` | 最簡單的 Python 應用程式 |
| `local_test.bat` | Windows 本地測試腳本 |
| `local_test.sh` | Linux/Mac 本地測試腳本 |
| `README.md` | 本說明檔案 |

## 🚀 如何使用

### 步驟 1: 本地測試

**Windows 用戶：**
```cmd
cd stage1-basics
local_test.bat
```

**Linux/Mac 用戶：**
```bash
cd stage1-basics
./local_test.sh
```

### 步驟 2: GitLab 部署

1. 將 `.gitlab-ci.yml.example` 複製到專案根目錄並重命名為 `.gitlab-ci.yml`：
   ```cmd
   # Windows
   copy stage1-basics\.gitlab-ci.yml.example .gitlab-ci.yml
   
   # Linux/Mac
   cp stage1-basics/.gitlab-ci.yml.example .gitlab-ci.yml
   ```

2. 提交並推送到 GitLab：
   ```bash
   git add .
   git commit -m "feat: 添加 Stage 1 GitLab CI 基礎配置"
   git push origin main
   ```

3. 在 GitLab 網頁介面觀察 Pipeline 執行

## 🎓 關鍵概念解析

### Pipeline 結構
```
Pipeline (整個 CI/CD 流程)
└── Stage: hello (問候階段)
    ├── Job: hello_world (問候任務)
    └── Job: environment_info (環境檢查任務)
```

### Job 執行順序
- **同一 Stage 內的 Jobs 並行執行**：`hello_world` 和 `environment_info` 會同時執行
- **不同 Stages 序列執行**：如果有多個 stages，會依序執行

### 重要的 GitLab CI 變數

| 變數名稱 | 說明 | 範例值 |
|---------|------|--------|
| `$CI_PROJECT_NAME` | 專案名稱 | `cicd-allyouneed` |
| `$CI_COMMIT_BRANCH` | 分支名稱 | `main` |
| `$CI_JOB_NAME` | 當前 Job 名稱 | `hello_world` |
| `$CI_JOB_STAGE` | 當前 Stage 名稱 | `hello` |
| `$CI_RUNNER_DESCRIPTION` | Runner 描述 | `gitlab-gitlab-runner-8cb8c594b-vth5b` |
| `$CI_PIPELINE_ID` | Pipeline ID | `12345` |
| `$CI_COMMIT_SHORT_SHA` | 短版本提交 ID | `a1b2c3d4` |

## 🔍 實際範例解析

### `.gitlab-ci.yml.example` 關鍵部分：

```yaml
# 定義執行階段
stages:
  - hello    # 只有一個階段

# 第一個 Job
hello_world:
  stage: hello          # 屬於 hello 階段
  tags:                 # 指定 runner 標籤
    - analytics
    - devops
  script:               # 要執行的命令
    - echo "歡迎訊息"
    - echo "當前時間：$(date)"
```

## ✅ 完成檢查清單

學完這個階段後，你應該能夠：

- [ ] 理解什麼是 Pipeline、Stage、Job
- [ ] 知道如何寫基本的 `.gitlab-ci.yml` 檔案
- [ ] 了解 Runner 標籤的作用
- [ ] 會使用 GitLab CI 內建變數
- [ ] 能夠在本地測試 CI 邏輯
- [ ] 成功觸發第一個 GitLab Pipeline

## 🚀 下一步

完成這個階段後，你可以進入：
**Stage 2: 多 Jobs 和 Stages** - 學習建立完整的 CI/CD 流程

---

**🎉 恭喜！你已經踏出了 GitLab CI/CD 的第一步！**
