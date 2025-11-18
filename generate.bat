@echo off
REM Windows 快速生成脚本
REM 用法: generate.bat <项目方案.md> [目标目录]

echo ========================================
echo Multi-Agent 代码生成系统
echo ========================================
echo.

REM 检查参数
if "%~1"=="" (
    echo 错误: 请提供项目方案文档路径
    echo.
    echo 用法: generate.bat ^<项目方案.md^> [目标目录]
    echo.
    echo 示例:
    echo   generate.bat my_project.md
    echo   generate.bat examples\project_plan.md ./my_project
    echo.
    pause
    exit /b 1
)

REM 检查文件是否存在
if not exist "%~1" (
    echo 错误: 文件不存在: %~1
    echo.
    pause
    exit /b 1
)

REM 确定目标目录
set TARGET_DIR=%~2
if "%TARGET_DIR%"=="" (
    set TARGET_DIR=.\workspace
)

echo 项目方案文档: %~1
echo 目标目录: %TARGET_DIR%
echo.

REM 检查虚拟环境
if exist "venv\Scripts\activate.bat" (
    echo 激活虚拟环境...
    call venv\Scripts\activate.bat
)

REM 检查配置
if not exist ".env" (
    echo 警告: 未找到 .env 配置文件
    echo 请先运行配置向导: python setup_config.py
    echo.
    pause
    exit /b 1
)

REM 执行生成
echo 开始生成代码...
echo.
python -m codegen.cli run "%~1" -t "%TARGET_DIR%"

REM 检查结果
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo 代码生成完成！
    echo ========================================
    echo.
    echo 生成的代码位于: %TARGET_DIR%
    echo.
    echo 下一步:
    echo   1. 进入目录: cd %TARGET_DIR%
    echo   2. 查看代码: dir /b
    echo   3. 安装依赖: pip install -r requirements.txt
    echo   4. 运行项目: python main.py 或 uvicorn main:app --reload
    echo.
) else (
    echo.
    echo ========================================
    echo 生成失败，请查看错误信息
    echo ========================================
    echo.
)

pause

