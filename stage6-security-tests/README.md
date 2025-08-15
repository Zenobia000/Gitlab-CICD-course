# 🛡️ Stage 6: 安全掃描和進階測試

掌握企業級的安全掃描技術，學習完整的安全測試、合規性檢查和品質保證體系。

## 📚 學習目標

在這個階段，你將學會：

1. **靜態應用安全測試 (SAST)**
   - Bandit Python 安全掃描
   - Semgrep 進階程式碼分析
   - 自定義安全規則開發

2. **動態應用安全測試 (DAST)**
   - Web 應用安全漏洞檢測
   - 注入攻擊防護驗證
   - OWASP ZAP 整合

3. **機密檢測和資料保護**
   - 原始碼機密掃描
   - GitLeaks 和 TruffleHog 整合
   - 敏感資料洩漏防護

4. **依賴漏洞管理**
   - Safety 已知漏洞檢查
   - pip-audit 依賴分析
   - 第三方套件風險評估

5. **合規性框架檢查**
   - GDPR 資料保護法規
   - ISO 27001 資訊安全管理
   - PCI DSS 支付安全標準
   - NIST 網路安全框架

6. **程式碼品質和效能**
   - 複雜度分析和可維護性
   - 效能基準測試
   - 記憶體使用分析

## 📁 檔案說明

| 檔案名稱 | 用途 |
|---------|------|
| `.gitlab-ci.yml.example` | 完整的安全掃描 CI/CD 配置 |
| `security_app.py` | 企業級安全測試應用程式 |
| `test_security_app.py` | 完整的安全功能測試套件 |
| `Dockerfile` | 多階段安全掃描容器環境 |
| `requirements.txt` | 安全掃描工具依賴清單 |
| `local_test.bat` | Windows 本地安全測試腳本 |
| `local_test.sh` | Linux/Mac 本地安全測試腳本 |
| `README.md` | 本說明檔案 |

## 🚀 如何使用

### 步驟 1: 本地安全測試

**Windows 用戶：**
```cmd
cd stage6-security-tests
local_test.bat
```

**Linux/Mac 用戶：**
```bash
cd stage6-security-tests
chmod +x local_test.sh
./local_test.sh
```

### 步驟 2: GitLab CI/CD 部署

1. 複製安全掃描配置：
   ```bash
   cp stage6-security-tests/.gitlab-ci.yml.example .gitlab-ci.yml
   ```

2. 設定 GitLab Variables (Settings > CI/CD > Variables)：
   ```
   SECURITY_SCAN_LEVEL=high
   COVERAGE_THRESHOLD=80
   SONARQUBE_TOKEN=your_token_here
   ```

3. 推送並觸發安全掃描流程：
   ```bash
   git add .
   git commit -m "feat: 添加企業級安全掃描流程"
   git push origin main
   ```

### 步驟 3: Docker 容器安全測試

```bash
# 建置安全掃描環境
docker build -t security-scanner --target scanner .

# 執行完整安全掃描
docker run --rm -v $(pwd)/reports:/app/reports security-scanner

# 運行開發環境
docker build -t security-dev --target development .
docker run -p 5000:5000 security-dev
```

## 🛡️ 安全掃描技術深度解析

### 🔍 靜態應用安全測試 (SAST)

#### Bandit 掃描配置
```yaml
bandit_sast_scan:
  script:
    - bandit -r . -f json -o reports/bandit_high.json -i -ll  # 高信心度
    - bandit -r . -f json -o reports/bandit_medium.json -i -l # 中等信心度
    - bandit -r . -f html -o reports/bandit_report.html       # 可視化報告
```

#### Semgrep 進階規則
```yaml
semgrep_advanced_sast:
  script:
    - semgrep --config=auto --json --output=reports/semgrep_auto.json .
    - semgrep --config=p/security-audit --json --output=reports/semgrep_security.json .
    - semgrep --config=p/python --json --output=reports/semgrep_python.json .
```

### 🌐 動態應用安全測試 (DAST)

#### Web 安全檢測
```python
class WebSecurityTester:
    def test_security_headers(self, base_url):
        """檢查必要的安全標頭"""
        required_headers = [
            'X-Content-Type-Options',
            'X-Frame-Options', 
            'X-XSS-Protection',
            'Strict-Transport-Security',
            'Content-Security-Policy'
        ]
    
    def test_injection_attacks(self, base_url):
        """測試常見注入攻擊"""
        payloads = [
            "1' OR '1'='1",           # SQL 注入
            "<script>alert('XSS')</script>", # XSS
            "../../../etc/passwd",    # 路徑遍歷
            "{{7*7}}"                # 模板注入
        ]
```

### 🔐 機密檢測和資料保護

#### 機密模式識別
```python
secret_patterns = [
    r'password\s*[=:]\s*["\']([^"\']+)["\']',
    r'api[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
    r'secret[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
    r'token\s*[=:]\s*["\']([^"\']+)["\']',
    r'aws[_-]?access[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
]
```

#### 工具整合策略
- **detect-secrets**: 基線機密檢測
- **TruffleHog**: Git 歷史掃描
- **GitLeaks**: 即時機密監控

### 📦 依賴漏洞管理

#### Safety 掃描整合
```yaml
dependency_audit:
  script:
    - safety check --json --output reports/safety_report.json
    - pip-audit --format=json --output=reports/pip_audit.json
```

#### 漏洞風險評估
```python
vulnerability_levels = {
    'critical': {'action': 'immediate_fix', 'sla': '24h'},
    'high': {'action': 'priority_fix', 'sla': '7d'}, 
    'medium': {'action': 'planned_fix', 'sla': '30d'},
    'low': {'action': 'monitor', 'sla': '90d'}
}
```

## 📋 合規性框架實作

### 🇪🇺 GDPR (General Data Protection Regulation)

#### 檢查項目
- **資料加密**: 敏感資料是否加密存儲
- **存取記錄**: 是否記錄資料存取日誌
- **資料保留**: 是否有資料保留政策
- **用戶同意**: 是否實作同意機制
- **違規通知**: 是否有資料外洩通知機制

```python
def check_gdpr_compliance(project_path):
    checks = {
        'data_encryption': check_encryption_usage(),
        'access_logging': check_logging_implementation(),
        'data_retention': check_retention_policy(),
        'user_consent': check_consent_mechanism(),
        'breach_notification': check_notification_system()
    }
    return calculate_compliance_score(checks)
```

### 🔒 ISO 27001 資訊安全管理

#### 控制域檢查
- **存取控制**: 身份驗證和授權機制
- **密碼學**: 加密和金鑰管理
- **實體安全**: 基礎設施保護
- **事件管理**: 安全事件回應
- **業務持續性**: 災難復原計畫

### 💳 PCI DSS 支付安全標準

#### 要求檢查
- **網路安全**: 防火牆和網路分段
- **持卡人資料保護**: 敏感資料加密
- **漏洞管理**: 定期安全評估
- **存取控制**: 基於需求的存取
- **監控測試**: 持續安全監控

### 🏛️ NIST 網路安全框架

#### 五大功能
- **識別 (Identify)**: 資產和風險管理
- **保護 (Protect)**: 安全控制實施
- **檢測 (Detect)**: 威脅監控
- **回應 (Respond)**: 事件處理
- **復原 (Recover)**: 業務復原

## 🧪 進階測試技術

### 效能基準測試
```python
@pytest.mark.benchmark
def test_security_scan_performance(benchmark):
    """基準測試：安全掃描效能"""
    result = benchmark(scanner.scan_directory, test_directory)
    assert result['scan_time'] < 10.0  # 10秒內完成
```

### 記憶體使用分析
```python
def profile_memory_usage():
    """分析記憶體使用模式"""
    process = psutil.Process()
    return {
        'rss_mb': process.memory_info().rss / 1024 / 1024,
        'memory_percent': process.memory_percent(),
        'cpu_percent': process.cpu_percent()
    }
```

### 負載測試
```python
def run_load_test(duration=30):
    """執行 Web 應用負載測試"""
    start_time = time.time()
    request_count = 0
    error_count = 0
    
    while time.time() - start_time < duration:
        try:
            response = requests.get(test_url)
            if response.status_code == 200:
                request_count += 1
            else:
                error_count += 1
        except:
            error_count += 1
    
    return calculate_performance_metrics(request_count, error_count, duration)
```

## 🐳 容器安全掃描

### 多階段安全建置
```dockerfile
# 安全工具層
FROM python:3.11-slim as security-tools
RUN apt-get update && apt-get install -y \
    nmap netcat-traditional chkrootkit
RUN pip install bandit safety semgrep

# 掃描執行層  
FROM security-tools as scanner
COPY . .
RUN ./scripts/run_security_scan.sh

# 生產安全層
FROM python:3.11-slim as production
COPY --from=scanner /app/verified_code ./
USER security
```

### Trivy 容器掃描
```yaml
container_security_scan:
  script:
    - docker run --rm -v $(pwd):/workspace \
        aquasec/trivy:latest filesystem \
        --format json --output /workspace/reports/trivy.json \
        /workspace
```

## 📊 安全儀表板和報告

### 綜合安全報告
```python
def generate_security_dashboard(reports_dir):
    """生成安全儀表板"""
    dashboard_data = {
        'scan_summary': aggregate_scan_results(),
        'vulnerability_metrics': calculate_vulnerability_metrics(),
        'compliance_scores': get_compliance_scores(),
        'trends': analyze_security_trends(),
        'recommendations': generate_recommendations()
    }
    
    return render_dashboard_html(dashboard_data)
```

### 風險評估矩陣
```python
risk_matrix = {
    ('high', 'high'): 'critical',      # 高機率 × 高影響 = 嚴重
    ('high', 'medium'): 'high',        # 高機率 × 中影響 = 高風險
    ('medium', 'high'): 'high',        # 中機率 × 高影響 = 高風險
    ('medium', 'medium'): 'medium',    # 中機率 × 中影響 = 中風險
    ('low', 'high'): 'medium',         # 低機率 × 高影響 = 中風險
}
```

## 🚪 品質門檻和自動化控制

### 安全門檻設定
```yaml
quality_gates:
  coverage_threshold: 80        # 測試覆蓋率門檻
  security_score: 85           # 安全評分門檻  
  vulnerability_limit: 0       # 高風險漏洞數量限制
  compliance_score: 80         # 合規性評分門檻
```

### 自動化決策邏輯
```python
def evaluate_quality_gates(metrics):
    """評估品質門檻"""
    gates = {
        'coverage': metrics['coverage'] >= COVERAGE_THRESHOLD,
        'security': metrics['security_score'] >= SECURITY_THRESHOLD,
        'vulnerabilities': metrics['high_vulns'] == 0,
        'compliance': metrics['compliance_score'] >= COMPLIANCE_THRESHOLD
    }
    
    return {
        'all_passed': all(gates.values()),
        'failed_gates': [k for k, v in gates.items() if not v],
        'recommendation': generate_improvement_plan(gates)
    }
```

## ✅ 完成檢查清單

學完這個階段後，你應該能夠：

- [ ] 設計和實作 SAST/DAST 安全掃描流程
- [ ] 整合多種安全掃描工具 (Bandit、Semgrep、Safety)
- [ ] 實作機密檢測和敏感資料保護
- [ ] 設計多框架合規性檢查系統
- [ ] 建立企業級程式碼品質標準
- [ ] 實作效能基準測試和監控
- [ ] 整合容器安全掃描流程
- [ ] 建立安全儀表板和報告系統
- [ ] 設計自動化品質門檻控制
- [ ] 實作風險評估和緩解策略

## 🎯 實際應用場景

### 場景一：金融科技公司
- **PCI DSS 合規**: 支付資料保護
- **高頻安全掃描**: 每次提交都掃描
- **零容忍政策**: 任何高風險漏洞都阻止部署

### 場景二：醫療保健應用
- **HIPAA 合規**: 病患資料保護
- **資料加密檢查**: 所有敏感資料必須加密
- **存取稽核**: 完整的存取記錄追蹤

### 場景三：電商平台
- **GDPR 合規**: 歐盟用戶資料保護
- **效能監控**: 交易處理效能要求
- **可用性測試**: 高併發負載測試

## 🚀 下一步

完成這個階段後，你可以進入：
**Stage 7: 部署策略和容器化** - 學習現代化的部署技術和 DevOps 實踐

---

**🎉 恭喜！你現在已經掌握了企業級的安全掃描和品質保證技能！**