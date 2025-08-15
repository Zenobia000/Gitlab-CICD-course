# 🎯 GitLab CI/CD 階段性學習專案結構規劃

## 📁 新的專案結構

```
cicd-allyouneed/
├── 📁 stage1-basics/                    # 階段一：基礎入門
│   ├── .gitlab-ci.yml.example          # Hello World Pipeline
│   ├── local_test.bat                   # Windows 本地測試
│   ├── local_test.sh                    # Linux/Mac 本地測試  
│   ├── simple_app.py                    # 最簡單的應用
│   └── README.md                        # 階段說明
│
├── 📁 stage2-multi-jobs/                # 階段二：多 Jobs 和 Stages
│   ├── .gitlab-ci.yml.example          # 完整 4 階段 Pipeline
│   ├── local_test.bat                   # 本地測試腳本
│   ├── local_test.sh                    # 本地測試腳本
│   ├── app.py                           # Flask 應用
│   ├── test_app.py                      # 單元測試
│   ├── requirements.txt                 # 依賴清單
│   └── README.md                        # 階段說明
│
├── 📁 stage3-variables/                 # 階段三：變數和配置
│   ├── .gitlab-ci.yml.example          # 變數使用範例
│   ├── local_test.bat                   # 本地測試
│   ├── local_test.sh                    # 本地測試
│   ├── config_app.py                    # 配置驅動應用
│   ├── configs/                         # 配置檔案夾
│   │   ├── development.env
│   │   ├── staging.env
│   │   └── production.env
│   └── README.md                        # 階段說明
│
├── 📁 stage4-conditions/                # 階段四：條件執行和分支策略
│   ├── .gitlab-ci.yml.example          # 條件執行範例
│   ├── local_test.bat                   # 本地測試
│   ├── local_test.sh                    # 本地測試
│   ├── feature_app.py                   # 功能分支應用
│   └── README.md                        # 階段說明
│
├── 📁 stage5-cache-artifacts/           # 階段五：快取和 Artifacts
│   ├── .gitlab-ci.yml.example          # 快取和產出物範例
│   ├── local_test.bat                   # 本地測試
│   ├── local_test.sh                    # 本地測試
│   ├── build_app.py                     # 建置應用
│   ├── Dockerfile                       # Docker 建置
│   └── README.md                        # 階段說明
│
├── 📁 stage6-security-tests/            # 階段六：安全和進階測試
│   ├── .gitlab-ci.yml.example          # 安全掃描和測試
│   ├── local_test.bat                   # 本地測試
│   ├── local_test.sh                    # 本地測試
│   ├── secure_app.py                    # 安全應用範例
│   ├── tests/                           # 測試套件
│   │   ├── unit/
│   │   ├── integration/
│   │   └── security/
│   └── README.md                        # 階段說明
│
├── 📁 stage7-deployment/                # 階段七：部署策略
│   ├── .gitlab-ci.yml.example          # 進階部署策略
│   ├── local_test.bat                   # 本地測試
│   ├── local_test.sh                    # 本地測試
│   ├── production_app.py                # 生產級應用
│   ├── k8s/                             # Kubernetes 配置
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── ingress.yaml
│   ├── docker-compose.yml               # Docker Compose
│   └── README.md                        # 階段說明
│
├── 📁 docs/                             # 完整學習文檔
│   ├── learning_guide.md                # 總體學習指南
│   ├── best_practices.md                # 最佳實踐
│   ├── troubleshooting.md               # 問題排除
│   └── advanced_topics.md               # 進階主題
│
├── .gitlab-ci.yml                       # 當前使用的 Pipeline（從範例複製）
├── README.md                            # 專案總說明
└── LEARNING_PATH.md                     # 學習路徑指南
```

## 🎯 每個階段的學習目標

### Stage 1: 基礎入門 
**目標**: 理解 CI/CD 基本概念
**應用**: 超簡單的 Hello World 應用
**重點**: Pipeline、Stage、Job 基本概念

### Stage 2: 多 Jobs 和 Stages
**目標**: 掌握完整的 CI/CD 流程
**應用**: Flask Web 應用 + 測試
**重點**: 並行執行、序列執行、條件控制

### Stage 3: 變數和配置
**目標**: 學習環境配置管理
**應用**: 多環境配置應用
**重點**: 變數、機密管理、環境特定配置

### Stage 4: 條件執行
**目標**: 掌握分支策略和觸發條件
**應用**: 功能分支開發流程
**重點**: 分支規則、手動觸發、條件邏輯

### Stage 5: 快取和 Artifacts
**目標**: 優化 Pipeline 性能
**應用**: 大型應用建置流程
**重點**: 依賴快取、建置產出物、跨 Job 檔案傳遞

### Stage 6: 安全和進階測試
**目標**: 企業級品質保證
**應用**: 安全型應用
**重點**: 安全掃描、測試覆蓋率、品質門檻

### Stage 7: 部署策略
**目標**: 生產級部署技術
**應用**: 微服務應用
**重點**: 滾動更新、藍綠部署、容器化部署

## 🚀 使用方式

1. **順序學習**: 從 stage1 開始，逐階段學習
2. **實際練習**: 每個階段都有可運行的應用
3. **本地測試**: 先用本地腳本驗證，再用 GitLab
4. **複製配置**: 將 `.gitlab-ci.yml.example` 複製到根目錄的 `.gitlab-ci.yml`

## 📋 學習追踪

每完成一個階段，更新你的學習進度：
- [ ] Stage 1: 基礎入門
- [ ] Stage 2: 多 Jobs 和 Stages  
- [ ] Stage 3: 變數和配置
- [ ] Stage 4: 條件執行
- [ ] Stage 5: 快取和 Artifacts
- [ ] Stage 6: 安全和進階測試
- [ ] Stage 7: 部署策略
