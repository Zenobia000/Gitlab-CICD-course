$ echo "🔍 執行程式碼品質檢查..."
🔍 執行程式碼品質檢查...
$ cd stage2-multi-jobs
$ flake8 app.py test_app.py --max-line-length=88
app.py:24:2: E999 SyntaxError: unmatched '}'
test_app.py:23:1: W293 blank line contains whitespace