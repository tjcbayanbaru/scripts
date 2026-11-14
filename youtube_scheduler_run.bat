@echo off
cd /d C:\Users\tjcbb\Documents\script

@echo off
REM Check if Python virtual environment is activated
if not defined VIRTUAL_ENV (
    :: Activate venv
    call .\venv\Scripts\activate.bat
)

:menu
echo =====================================
echo [Scheduler] TJC Bayan Baru Live Stream
echo =====================================
echo.
echo Enter your choice:
echo   1. Schedule for CURRENT month
echo   2. Schedule for NEXT month
echo   3. Private All Past Live Videos
echo   9. Exit
echo.

set /p choice=Choice (1/2/3/9): 

if "%choice%"=="1" (
    python youtube_scheduler.py
    goto menu
) else if "%choice%"=="2" (
    python youtube_scheduler.py next
    goto menu
) else if "%choice%"=="3" (
    python youtube_scheduler.py private
    goto menu
) else if "%choice%"=="9" (
    echo Exiting... Goodbye!
    goto end
) else (
    echo ⚠️ Invalid choice. Please enter 1, 2, 3, or 9.
    goto menu
)

:end
