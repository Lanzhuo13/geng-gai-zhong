@echo off
chcp 65001 >nul
echo 🔧 正在修复程序语法错误...

cd /d "D:\桌面\商品信息智能解析系统"

echo 📝 正在创建修复版本...
python -c "
with open('main_large_data.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复语法错误
content = content.replace(
    '                print(\"\r\n📊 正在自动生成数据透视表...\")',
    '                print(\"\n📊 正在自动生成数据透视表...\")'
)

with open('main_large_data.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ 语法错误已修复')
"

echo 🧪 正在测试修复结果...
python -m py_compile main_large_data.py

if %errorlevel% equ 0 (
    echo ✅ 语法检查通过！程序已修复
    echo.
    echo 🚀 现在可以正常运行程序了！
    echo 💡 双击: 运行系统.bat
) else (
    echo ❌ 修复失败，请检查代码
)

pause