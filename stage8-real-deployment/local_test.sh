#!/bin/bash
# 🚀 Stage 8 - Linux/Mac 本地測試腳本 (真實部署流程)

set -e  # 遇到錯誤立即退出

echo ""
echo "==============================================="
echo "🚀 Stage 8 - 真實部署流程本地測試"
echo "==============================================="
echo ""

# 設定環境變數
export ENVIRONMENT=development
export SECRET_KEY=local-dev-secret-key
export DATABASE_URL=sqlite:///local_dev.db
export HOST=127.0.0.1
export PORT=5000

echo "📋 環境設定:"
echo "   ENVIRONMENT: $ENVIRONMENT"
echo "   HOST: $HOST"
echo "   PORT: $PORT"
echo "   DATABASE_URL: $DATABASE_URL"
echo ""

# 檢查 Python 是否安裝
if ! command -v python3 &> /dev/null; then
    echo "❌ 錯誤: 找不到 Python3，請先安裝 Python 3.11+"
    exit 1
fi

echo "✅ Python 版本檢查通過"
python3 --version
echo ""

# 安裝相依套件
echo "📦 安裝相依套件..."
pip3 install -r requirements.txt
echo "✅ 相依套件安裝完成"
echo ""

# 執行測試
echo "🧪 執行單元測試..."
python3 -m pytest test_deployment_app.py -v --cov=deployment_app
echo "✅ 所有測試通過"
echo ""

# 程式碼品質檢查
echo "🔍 程式碼品質檢查..."
if flake8 deployment_app.py test_deployment_app.py --max-line-length=120; then
    echo "✅ 程式碼品質檢查通過"
else
    echo "⚠️  程式碼品質檢查發現問題"
fi
echo ""

# Docker 相關測試 (可選)
if command -v docker &> /dev/null; then
    echo "🐳 Docker 可用，執行容器測試..."
    
    echo "   建置 Docker Image..."
    if docker build -t cicd-learning-local:latest .; then
        echo "✅ Docker Image 建置成功"
        
        echo "   測試 Docker 容器..."
        docker run --rm -d --name cicd-learning-test -p 5001:5000 -e ENVIRONMENT=testing cicd-learning-local:latest
        sleep 5
        
        # 健康檢查
        if curl -f http://localhost:5001/health > /dev/null 2>&1; then
            echo "✅ Docker 容器健康檢查通過"
        else
            echo "❌ Docker 容器健康檢查失敗"
        fi
        
        echo "   停止測試容器..."
        docker stop cicd-learning-test > /dev/null 2>&1 || true
    else
        echo "❌ Docker Image 建置失敗"
    fi
    echo ""
else
    echo "⚠️  Docker 未安裝，跳過容器測試"
    echo ""
fi

# 啟動本地開發伺服器
echo "🎯 準備啟動本地開發伺服器..."
echo ""
echo "📍 應用程式將在以下位置啟動:"
echo "   🏠 首頁: http://$HOST:$PORT/"
echo "   🏥 健康檢查: http://$HOST:$PORT/health"
echo "   📊 系統狀態: http://$HOST:$PORT/api/status"
echo "   🏷️  版本資訊: http://$HOST:$PORT/api/version"
echo "   📈 應用程式指標: http://$HOST:$PORT/api/metrics"
echo "   🧪 測試端點: http://$HOST:$PORT/api/test"
echo ""
echo "按 Enter 啟動伺服器，或 Ctrl+C 退出..."
read

echo "🚀 啟動本地開發伺服器..."
python3 deployment_app.py


