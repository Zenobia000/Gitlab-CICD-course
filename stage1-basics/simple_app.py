#!/usr/bin/env python3
"""
🐍 Stage 1 - 最簡單的 Python 應用程式
學習目標：建立一個最基本的可執行程式
"""

import datetime
import os


def main():
    """主函數 - 顯示基本資訊"""
    print("🚀 Stage 1 - 基礎 Python 應用程式") 
    print("=" * 40)
    
    # 顯示當前時間
    current_time = datetime.datetime.now()
    print(f"📅 當前時間: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 顯示環境資訊
    print(f"🖥️  作業系統: {os.name}")
    print(f"📁 當前目錄: {os.getcwd()}")
    
    # 顯示 GitLab CI 變數（如果存在）
    ci_variables = {
        'CI_PROJECT_NAME': os.getenv('CI_PROJECT_NAME', '本地執行'),
        'CI_COMMIT_BRANCH': os.getenv('CI_COMMIT_BRANCH', '本地分支'),
        'CI_JOB_NAME': os.getenv('CI_JOB_NAME', '本地任務'),
        'CI_RUNNER_DESCRIPTION': os.getenv('CI_RUNNER_DESCRIPTION', '本地環境')
    }
    
    print("\n🎯 GitLab CI 環境變數:")
    for key, value in ci_variables.items():
        print(f"  {key}: {value}")
    
    print("\n✅ 應用程式執行完成！")
    return 0


def get_greeting(name="GitLab CI 學習者"):
    """返回問候訊息"""
    return f"你好，{name}！歡迎學習 GitLab CI/CD 🎉"


def calculate_sum(a, b):
    """簡單的加法運算 - 用於後續測試演示"""
    return a + b


if __name__ == "__main__":
    # 執行主程式
    result = main()
    
    # 顯示問候訊息
    print("\n" + get_greeting())
    
    # 示範簡單運算
    sum_result = calculate_sum(5, 3)
    print(f"🔢 示範運算: 5 + 3 = {sum_result}")
    
    exit(result)
