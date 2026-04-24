@echo off
chcp 65001
if not exist "venv" (
    python -m venv venv
    call venv\Scripts\activate
    echo "设置pip源"
    pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn
    echo "安装依赖，请稍后" 
    pip install -r requirements.txt
    python.exe -m pip install --upgrade pip
)

call venv\Scripts\activate
echo "清除缓存"
python clean.py

echo "启动程序"
python main.py
pause