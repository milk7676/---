@echo off
chcp 65001 >nul
title 兰城供水管网数据分析软件 v1.0.1

:: 设置颜色和样式
color 0A

echo ========================================
echo 兰城供水管网数据分析软件 v1.0.1
echo Lancheng Water Supply Network Data Analysis
echo ========================================
echo.

:: 记录启动时间
set "START_TIME=%date% %time%"
echo 启动时间: %START_TIME%

:: 设置工作目录
set "WORK_DIR=%~dp0"
set "WORK_DIR=%WORK_DIR:~0,-1%"
cd /d "%WORK_DIR%"

echo 工作目录: %WORK_DIR%
echo.

:: 创建日志目录
if not exist "logs" mkdir "logs"

:: 设置日志文件
set "LOG_FILE=logs\startup_%date:~0,4%%date:~5,2%%date:~8,2%.log"

:: 记录启动日志
echo [%date% %time%] 软件启动 >> "%LOG_FILE%"

:: 检查Python环境
echo 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python环境
    echo.
    echo 解决方案:
    echo 1. 安装Python 3.7+ 从 https://www.python.org/
    echo 2. 确保Python已添加到系统PATH
    echo 3. 重启命令提示符
    echo.
    echo [%date% %time%] 错误: Python环境未找到 >> "%LOG_FILE%"
    pause
    exit /b 1
)

:: 显示Python版本
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set "PYTHON_VERSION=%%i"
echo ✅ %PYTHON_VERSION%

:: 检查关键依赖
echo.
echo 检查关键依赖包...
python -c "import pandas, numpy, matplotlib, seaborn, openpyxl" >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 缺少必要的依赖包
    echo.
    echo 解决方案:
    echo 1. 运行: install_dependencies.bat
    echo 2. 或手动安装: pip install pandas numpy matplotlib seaborn openpyxl
    echo.
    echo [%date% %time%] 错误: 依赖包缺失 >> "%LOG_FILE%"
    
    set /p install_deps="是否现在自动安装依赖包? (y/n): "
    if /i "%install_deps%"=="y" (
        echo.
        echo 正在安装依赖包...
        call install_dependencies.bat
        if errorlevel 1 (
            echo 依赖包安装失败，请手动安装
            pause
            exit /b 1
        )
    ) else (
        pause
        exit /b 1
    )
)

echo ✅ 依赖包检查通过

:: 检查主程序文件
echo.
echo 检查主程序文件...
if not exist "供水管网数据分析软件.py" (
    echo ❌ 错误: 主程序文件不存在
    echo [%date% %time%] 错误: 主程序文件缺失 >> "%LOG_FILE%"
    pause
    exit /b 1
)

if not exist "可视化图表生成器.py" (
    echo ⚠️  警告: 可视化模块不存在，部分功能可能不可用
    echo [%date% %time%] 警告: 可视化模块缺失 >> "%LOG_FILE%"
)

if not exist "高级数据分析模块.py" (
    echo ⚠️  警告: 高级分析模块不存在，高级功能不可用
    echo [%date% %time%] 警告: 高级分析模块缺失 >> "%LOG_FILE%"
)

echo ✅ 程序文件检查完成

:: 设置环境变量
echo.
echo 配置运行环境...
set "PYTHONPATH=%WORK_DIR%;%PYTHONPATH%"
set "PYTHONIOENCODING=utf-8"
set "PYTHONUNBUFFERED=1"

:: 创建必要目录
if not exist "数据" mkdir "数据"
if not exist "高级分析图表" mkdir "高级分析图表"
if not exist "导出" mkdir "导出"
if not exist "备份" mkdir "备份"

echo ✅ 环境配置完成

:: 启动主程序
echo.
echo ========================================
echo 正在启动主程序...
echo ========================================
echo.

echo [%date% %time%] 主程序启动 >> "%LOG_FILE%"

:: 使用pythonw启动GUI程序（无控制台窗口）
set /p console_mode="是否在控制台模式下运行? (y/n, 默认n): "
if /i "%console_mode%"=="y" (
    python "供水管网数据分析软件.py"
    set "EXIT_CODE=%errorlevel%"
) else (
    start "" pythonw "供水管网数据分析软件.py"
    set "EXIT_CODE=0"
    echo 程序已在后台启动，可以关闭此窗口
    timeout /t 3 >nul
    exit /b 0
)

:: 错误处理
if %EXIT_CODE% neq 0 (
    echo.
    echo ========================================
    echo ❌ 程序异常退出 (错误代码: %EXIT_CODE%)
    echo ========================================
    echo.
    echo 可能的原因:
    echo 1. Python环境问题
    echo 2. 依赖包版本不兼容
    echo 3. 系统资源不足
    echo 4. 文件权限问题
    echo.
    echo 解决建议:
    echo 1. 运行环境检测: python setup_environment.py
    echo 2. 重新安装依赖: install_dependencies.bat
    echo 3. 查看日志文件: %LOG_FILE%
    echo 4. 以管理员身份运行
    echo.
    echo [%date% %time%] 程序异常退出，错误代码: %EXIT_CODE% >> "%LOG_FILE%"
) else (
    echo.
    echo ========================================
    echo ✅ 程序正常退出
    echo ========================================
    echo [%date% %time%] 程序正常退出 >> "%LOG_FILE%"
)

:: 显示运行时间
set "END_TIME=%date% %time%"
echo.
echo 启动时间: %START_TIME%
echo 结束时间: %END_TIME%
echo 日志文件: %LOG_FILE%
echo.

pause