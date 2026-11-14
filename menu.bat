@echo off
setlocal EnableExtensions EnableDelayedExpansion

:: Save current directory
set "ORIG_DIR=%CD%"

if not defined VIRTUAL_ENV (
    if exist ".\venv\Scripts\activate.bat" (
        call ".\venv\Scripts\activate.bat"
    )
)

:: If called with a parameter, run directly
if not "%~1"=="" (
    set "CalledFromScript=1"
    set "choice=%~1"
    goto ProcessChoice
)

:: ============================================================================
:: MAIN MENU
:: ============================================================================
:MENU
echo.
echo =====================================
echo        TJC Bayan Baru Script
echo =====================================
echo.
echo * * * * * FOR STARTUP USE * * * * * *
echo *                                   *
echo * 0. Run "1~8"                      *
echo * 1. Check Wifi connection          *
echo * 2. Update OneDrive                *
echo * 3. Open Excel                     *
echo * 4. Open PowerPoint                *
echo * 5. Open Chrome                    *
echo * 6. Open OBS                       *
echo * 7. Start YouTube Live Check Script*
echo * 8. Start Copilot                  *
echo *                                   *
echo * * * * * FOR STARTUP USE * * * * * *
echo.
echo 9. Restart Excel and PowerPoint
echo 10. Schedule YouTube live stream for CURRENT month
echo 11. Schedule YouTube live stream for NEXT month
echo 12. Private All Past Live Videos
echo 99. Exit
echo.

set "choice="
set /P "choice=Choice: "

:ProcessChoice
if /I "!choice!"=="0" (
    call "C:\Users\tjcbb\Documents\script\service_startup_script.bat"
)

if /I "!choice!"=="1" (
    echo Checking if Wi-Fi is connected...

    :WAIT_FOR_CONNECTION
    ping -n 1 8.8.8.8 >nul 2>&1
    if errorlevel 1 (
        echo No Wi-Fi connection detected. Retrying in 10 seconds...
        timeout /t 10 /nobreak >nul
        goto WAIT_FOR_CONNECTION
    )

    echo Wi-Fi is connected.
)

if /I "!choice!"=="2" (
    echo Starting OneDrive...

    tasklist /FI "IMAGENAME eq OneDrive.exe" | find /I "OneDrive.exe" >nul
    if errorlevel 1 (
        start "" "C:\Program Files\Microsoft OneDrive\OneDrive.exe" /background
    )

    echo Updating OneDrive...
    "C:\Program Files\Microsoft OneDrive\OneDrive.exe" /update /background
)

if /I "!choice!"=="3" (
    tasklist /FI "IMAGENAME eq EXCEL.EXE" | find /I "EXCEL.EXE" >nul
    if errorlevel 1 (
        echo Opening Excel...
        start /min "" "C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE"
    ) else (
        echo Excel is already running.
    )
)

if /I "!choice!"=="4" (
    tasklist /FI "IMAGENAME eq POWERPNT.EXE" | find /I "POWERPNT.EXE" >nul
    if errorlevel 1 (
        echo Opening PowerPoint...
        start "" "C:\Users\tjcbb\OneDrive\Documents\Service_Package_Livestream.pptx"
    ) else (
        echo PowerPoint is already running.
    )
)

if /I "!choice!"=="5" (
    tasklist /FI "IMAGENAME eq chrome.exe" | find /I "chrome.exe" >nul
    if errorlevel 1 (
        echo Opening Chrome...
        start "" "C:\Program Files\Google\Chrome\Application\chrome.exe"
    ) else (
        echo Chrome is already running.
    )
)

if /I "!choice!"=="6" (
    tasklist /FI "IMAGENAME eq obs64.exe" | find /I "obs64.exe" >nul
    if errorlevel 1 (
        echo Opening OBS...
        pushd "C:\Program Files\obs-studio\bin\64bit"
        start "" obs64.exe
        popd
    ) else (
        echo OBS is already running.
    )
)

if /I "!choice!"=="7" (
    tasklist /FI "IMAGENAME eq pythonw.exe" | find /I "pythonw.exe" >nul

    if errorlevel 1 (
        echo Starting YouTube Live Checker...
        start "" "C:\Users\tjcbb\Documents\script\venv\Scripts\pythonw.exe" "C:\Users\tjcbb\Documents\script\live_check_script.py"
    ) else (
        echo YouTube Live Checker is already running.
    )
)

if /I "!choice!"=="8" (
    :: Check if a Command Prompt window with the title "Github Copilot" is already open
    tasklist /FI "WINDOWTITLE eq Github Copilot*" | find /I "cmd.exe" >nul

    if errorlevel 1 (
        echo Starting Copilot CLI script...
        call "C:\Users\tjcbb\Documents\script\copilot_startup_script.bat"
    ) else (
        echo Copilot terminal is already open. Skipping.
    )
)

if /I "!choice!"=="9" (
    echo.
    echo ARE YOU SURE?
    echo This will close Excel and PowerPoint.
    echo.

    set "confirm="
    set /P "confirm=Type YES to confirm: "

    @REM echo.
    @REM echo You typed: [!confirm!]
    @REM echo.

    if not "!confirm!"=="YES" (
        echo YES is not typed. Cancel.
        timeout /t 2 >nul
        exit /b
    )

    echo Closing PowerPoint...

    tasklist /FI "IMAGENAME eq POWERPNT.EXE" | find /I "POWERPNT.EXE" >nul
    if not errorlevel 1 (
        taskkill /F /IM POWERPNT.EXE >nul 2>&1
    )

    timeout /t 2 /nobreak >nul

    echo Closing Excel...

    tasklist /FI "IMAGENAME eq EXCEL.EXE" | find /I "EXCEL.EXE" >nul
    if not errorlevel 1 (
        taskkill /F /IM EXCEL.EXE >nul 2>&1
    )

    timeout /t 2 /nobreak >nul

    echo Starting Excel...
    start /min "" "C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE"

    timeout /t 2 /nobreak >nul

    echo Starting PowerPoint...
    start "" "C:\Users\tjcbb\OneDrive\Documents\Service_Package_Livestream.pptx"

    echo.
    echo Restart complete.
)

if /I "!choice!"=="10" (
    python youtube_scheduler.py
)

if /I "!choice!"=="11" (
    python youtube_scheduler.py private
)

if /I "!choice!"=="12" (
    python youtube_scheduler.py private
)

if /I "!choice!"=="99" (
    exit /b
)

if defined CalledFromScript (
    timeout /t 3 /nobreak >nul
    exit /b 0
)
goto MENU

