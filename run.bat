@echo off
echo ===================================================
echo     WanderCheap Engine v2.0 - Launcher
echo ===================================================
echo.
echo [1/2] Checking Requirements...
py -m pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo [!] 'py' launcher failed. Trying 'python'...
    python -m pip install -r requirements.txt --quiet
)

if %errorlevel% neq 0 (
    echo.
    echo [!] ERROR: Python not found. Install Python and check "Add to PATH".
    pause
    exit /b
)

echo.
echo [2/2] Starting Engine...
echo.
echo Usage:
echo   Single:  py main.py --topic "Your Topic Here"
echo   Batch:   py main.py --batch topics.txt
echo   Help:    py main.py --help
echo.

if "%~1"=="" (
    py main.py
) else (
    py main.py %*
)

if %errorlevel% neq 0 (
    if "%~1"=="" (
        python main.py
    ) else (
        python main.py %*
    )
)
echo.
pause
