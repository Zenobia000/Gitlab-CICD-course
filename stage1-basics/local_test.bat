@echo off
chcp 65001 >nul
REM 🧪 Stage 1 - Windows 本地測試腳本
REM 學習目標：在本地環境模擬 GitLab CI 的執行

echo.
echo ========================================
echo 🚀 Stage 1 - 基礎 CI/CD 本地測試
echo ========================================
echo.

REM 檢查 Python 是否安裝
echo 📋 步驟 1: 檢查 Python 環境
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安裝或不在 PATH 中
    echo 請先安裝 Python 3.x
    pause
    exit /b 1
)
echo ✅ Python 環境檢查完成
echo.

REM 模擬 GitLab CI 環境變數
echo 📋 步驟 2: 設定模擬環境變數
set CI_PROJECT_NAME=cicd-allyouneed
set CI_COMMIT_BRANCH=main
set CI_JOB_NAME=local_test
set CI_RUNNER_DESCRIPTION=local-windows-runner
set CI_PIPELINE_ID=999
echo ✅ 環境變數設定完成
echo.

REM 執行 Hello World 模擬
echo 📋 步驟 3: 執行 Hello World 任務
echo 🚀 歡迎來到 GitLab CI/CD 世界！
echo 當前時間：%date% %time%
echo 執行的 Runner：%CI_RUNNER_DESCRIPTION%
echo 專案名稱：%CI_PROJECT_NAME%
echo 分支名稱：%CI_COMMIT_BRANCH%
echo 提交 ID：local-commit
echo ✅ Hello World 任務完成
echo.

REM 執行環境資訊檢查
echo 📋 步驟 4: 環境資訊檢查
echo 🔍 檢查執行環境資訊
echo 作業系統：Windows
echo 目前路徑：%cd%
echo 環境變數：
echo   CI_JOB_NAME = %CI_JOB_NAME%
echo   CI_JOB_STAGE = hello
echo   CI_PIPELINE_ID = %CI_PIPELINE_ID%
echo ✅ 環境檢查完成
echo.

REM 執行 Python 應用程式
echo 📋 步驟 5: 執行 Python 應用程式
python simple_app.py
if %errorlevel% neq 0 (
    echo ❌ Python 應用程式執行失敗
    pause
    exit /b 1
)
echo ✅ Python 應用程式執行完成
echo.

echo ========================================
echo 🎉 Stage 1 本地測試全部完成！
echo ========================================
echo.
echo 📚 學習總結:
echo 1. 理解了 GitLab CI 的基本概念
echo 2. 學會了 stages 和 jobs 的設定
echo 3. 了解了 GitLab CI 環境變數的使用
echo 4. 建立了第一個可執行的 Python 應用
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄的 .gitlab-ci.yml
echo 2. 將代碼推送到 GitLab 觸發真正的 Pipeline
echo 3. 進入 Stage 2 學習多 Jobs 和 Stages
echo.
pause
