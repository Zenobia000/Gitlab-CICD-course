# 🚀 真實部署配置指南

## 📋 部署前置準備

### **1. GitLab CI 變數設定**

在 GitLab 專案的 **Settings → CI/CD → Variables** 中設定：

```bash
# SSH 認證
SSH_PRIVATE_KEY          # SSH 私鑰 (用於連線到部署伺服器)

# 伺服器資訊
STAGING_SERVER           # 測試伺服器位址，例如：staging.deltaos.corp
PRODUCTION_SERVER        # 生產伺服器位址，例如：production.deltaos.corp
DEPLOY_USER             # 部署使用者，例如：deployer

# 資料庫連線
STAGING_DB_URL          # 測試環境資料庫，例如：postgresql://user:pass@staging-db:5432/app
PRODUCTION_DB_URL       # 生產環境資料庫，例如：postgresql://user:pass@prod-db:5432/app

# Registry 認證 (GitLab 內建)
CI_REGISTRY_USER        # 自動提供
CI_REGISTRY_PASSWORD    # 自動提供
CI_REGISTRY             # 自動提供
```

### **2. 目標伺服器準備**

#### **安裝 Docker**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker

# CentOS/RHEL
sudo yum install docker docker-compose
sudo systemctl start docker
sudo systemctl enable docker
```

#### **建立部署使用者**
```bash
# 建立 deployer 使用者
sudo useradd -m -s /bin/bash deployer
sudo usermod -aG docker deployer

# 設定 SSH 公鑰認證
sudo mkdir -p /home/deployer/.ssh
sudo vim /home/deployer/.ssh/authorized_keys
# 貼上 SSH 公鑰內容
sudo chown -R deployer:deployer /home/deployer/.ssh
sudo chmod 700 /home/deployer/.ssh
sudo chmod 600 /home/deployer/.ssh/authorized_keys
```

#### **準備部署目錄**
```bash
sudo mkdir -p /opt/cicd-learning
sudo chown deployer:deployer /opt/cicd-learning
```

### **3. 網路設定**

#### **防火牆設定**
```bash
# 允許 SSH (22) 和應用程式 (8080) 端口
sudo ufw allow 22
sudo ufw allow 8080
sudo ufw enable
```

#### **Nginx 反向代理 (可選)**
```bash
# 安裝 Nginx
sudo apt install nginx

# 配置檔案：/etc/nginx/sites-available/cicd-learning
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /health {
        proxy_pass http://127.0.0.1:8080/health;
        access_log off;
    }
}

# 啟用站點
sudo ln -s /etc/nginx/sites-available/cicd-learning /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 🔧 部署流程詳解

### **階段 1：測試完成**
```yaml
test_application:
  stage: test
  script:
    - python -m pytest tests/ -v --cov=app
    - flake8 . --max-line-length=120
```

### **階段 2：建置 Docker Image**
```yaml
build_docker_image:
  stage: build
  script:
    # 建置多平台 Image
    - docker build -t $DOCKER_IMAGE_NAME:$DOCKER_TAG .
    
    # 標記 Registry Image
    - docker tag $DOCKER_IMAGE_NAME:$DOCKER_TAG $CI_REGISTRY_IMAGE:$DOCKER_TAG
    - docker tag $DOCKER_IMAGE_NAME:latest $CI_REGISTRY_IMAGE:latest
```

### **階段 3：推送到 Registry**
```yaml
push_to_registry:
  stage: registry
  script:
    # 登入 GitLab Container Registry
    - echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER --password-stdin $CI_REGISTRY
    
    # 推送 Image
    - docker push $CI_REGISTRY_IMAGE:$DOCKER_TAG
    - docker push $CI_REGISTRY_IMAGE:latest
```

### **階段 4：部署到測試環境**
```yaml
deploy_staging:
  stage: deploy
  script:
    # SSH 到測試伺服器執行部署
    - ssh $DEPLOY_USER@$STAGING_SERVER "bash -s" << 'EOF'
        # 登入 Registry
        echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER --password-stdin $CI_REGISTRY
        
        # 拉取新 Image
        docker pull $CI_REGISTRY_IMAGE:$DOCKER_TAG
        
        # 停止舊容器
        docker stop cicd-learning-staging || true
        docker rm cicd-learning-staging || true
        
        # 啟動新容器
        docker run -d \
          --name cicd-learning-staging \
          --restart unless-stopped \
          -p 8080:5000 \
          -e ENVIRONMENT=staging \
          -e DATABASE_URL=$STAGING_DB_URL \
          $CI_REGISTRY_IMAGE:$DOCKER_TAG
        
        # 健康檢查
        sleep 10
        curl -f http://localhost:8080/health
      EOF
```

### **階段 5：部署到生產環境 (手動)**
```yaml
deploy_production:
  stage: deploy
  when: manual  # 手動觸發，確保安全
  script:
    # 零停機滾動更新
    - ssh $DEPLOY_USER@$PRODUCTION_SERVER "bash -s" << 'EOF'
        # 拉取新版本
        docker pull $CI_REGISTRY_IMAGE:$DOCKER_TAG
        
        # 啟動新容器 (暫時 port)
        docker run -d \
          --name cicd-learning-prod-new \
          -p 8081:5000 \
          -e ENVIRONMENT=production \
          -e DATABASE_URL=$PRODUCTION_DB_URL \
          $CI_REGISTRY_IMAGE:$DOCKER_TAG
        
        # 健康檢查
        sleep 15
        if curl -f http://localhost:8081/health; then
          # 切換流量
          sudo sed -i 's/8080/8081/g' /etc/nginx/sites-enabled/cicd-learning
          sudo nginx -s reload
          
          # 停止舊容器
          docker stop cicd-learning-prod || true
          docker rm cicd-learning-prod || true
          
          # 重新命名並調整 port
          docker stop cicd-learning-prod-new
          docker run -d \
            --name cicd-learning-prod \
            --restart unless-stopped \
            -p 8080:5000 \
            -e ENVIRONMENT=production \
            -e DATABASE_URL=$PRODUCTION_DB_URL \
            $CI_REGISTRY_IMAGE:$DOCKER_TAG
          
          # 恢復 Nginx 設定
          sudo sed -i 's/8081/8080/g' /etc/nginx/sites-enabled/cicd-learning
          sudo nginx -s reload
        else
          # 回滾：移除失敗的容器
          docker stop cicd-learning-prod-new || true
          docker rm cicd-learning-prod-new || true
          exit 1
        fi
      EOF
```

## 🔐 安全配置

### **SSH Key 生成**
```bash
# 在本地生成 SSH Key Pair
ssh-keygen -t rsa -b 4096 -C "gitlab-ci@your-company.com" -f gitlab-ci-key

# 私鑰內容複製到 GitLab CI 變數 SSH_PRIVATE_KEY
cat gitlab-ci-key

# 公鑰內容加到伺服器 authorized_keys
cat gitlab-ci-key.pub
```

### **Registry 權限**
```bash
# GitLab Container Registry 自動處理認證
# 使用內建變數：
# - CI_REGISTRY_USER
# - CI_REGISTRY_PASSWORD  
# - CI_REGISTRY
```

### **資料庫安全**
```bash
# 使用環境變數，不要硬編碼
DATABASE_URL=postgresql://username:password@host:port/database

# 在 GitLab CI Variables 中設為 "Protected" 和 "Masked"
```

## 📊 監控和告警

### **健康檢查監控**
```bash
# 在伺服器上設定健康檢查
#!/bin/bash
# /opt/scripts/health_check.sh

if curl -f http://localhost:8080/health > /dev/null 2>&1; then
    echo "✅ Application healthy"
    exit 0
else
    echo "❌ Application unhealthy" 
    # 發送告警
    curl -X POST "https://your-slack-webhook" \
      -H 'Content-type: application/json' \
      --data '{"text":"🚨 Application health check failed!"}'
    exit 1
fi

# 加入 crontab
*/5 * * * * /opt/scripts/health_check.sh
```

### **日誌收集**
```bash
# 使用 Docker 日誌
docker logs cicd-learning-prod

# 或設定日誌轉發到集中式日誌系統
docker run -d \
  --log-driver=syslog \
  --log-opt syslog-address=tcp://log-server:514 \
  --name cicd-learning-prod \
  myapp:latest
```

## 🔄 故障排除

### **常見問題**

#### **1. SSH 連線失敗**
```bash
# 檢查 SSH 設定
ssh -v $DEPLOY_USER@$SERVER

# 檢查防火牆
sudo ufw status

# 檢查 SSH 服務
sudo systemctl status ssh
```

#### **2. Docker 拉取失敗**
```bash
# 手動登入測試
echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER --password-stdin $CI_REGISTRY

# 檢查網路連線
curl -I $CI_REGISTRY

# 檢查磁碟空間
df -h
docker system df
```

#### **3. 容器啟動失敗**
```bash
# 檢查容器日誌
docker logs cicd-learning-prod

# 檢查 port 衝突
netstat -tlnp | grep 8080

# 檢查環境變數
docker exec cicd-learning-prod env
```

#### **4. 健康檢查失敗**
```bash
# 手動測試健康檢查
curl -v http://localhost:8080/health

# 檢查應用程式日誌
docker logs cicd-learning-prod

# 檢查資料庫連線
docker exec cicd-learning-prod python -c "import psycopg2; conn=psycopg2.connect('$DATABASE_URL'); print('DB OK')"
```

## 🎯 最佳實務總結

✅ **自動化測試** - 確保程式碼品質  
✅ **多階段建置** - 優化 Docker Image 大小  
✅ **Registry 管理** - 版本控制和安全性  
✅ **零停機部署** - 滾動更新策略  
✅ **健康檢查** - 自動偵測和回滾  
✅ **環境隔離** - 配置分離和安全控制  
✅ **監控告警** - 主動問題偵測  
✅ **日誌管理** - 故障排除和審計  

---

**這就是企業級 Docker 部署的完整流程！🚀**

