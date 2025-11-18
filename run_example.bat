@echo off
REM Windows 批处理脚本 - 运行示例项目

echo Multi-Agent 代码生成系统 - 运行示例
echo =====================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo 错误: 未找到虚拟环境，请先运行以下命令创建虚拟环境：
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    exit /b 1
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 检查 .env 文件
if not exist ".env" (
    echo 警告: 未找到 .env 文件
    echo 请从 .env.example 复制并配置 API 密钥：
    echo   copy .env.example .env
    echo.
    pause
    exit /b 1
)

REM 运行示例
echo 开始运行示例项目...
echo.
python -m codegen.cli run examples\project_plan.md -t .\workspace

echo.
echo 完成！生成的代码位于 workspace\ 目录
pause

