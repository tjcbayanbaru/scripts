@echo off
cd /d C:\Users\tjcbb\Documents\script

@echo off
:: Check if Python virtual environment is activated
if not defined VIRTUAL_ENV (
    :: Activate venv
    call .\venv\Scripts\activate.bat
)

echo Opening python script that checks youtube live or not
:: Check the tasklist, check if the script already running
tasklist /FI "IMAGENAME eq pythonw.exe" | find /I "pythonw.exe" >nul
if errorlevel 1 (
	start "" C:\Users\tjcbb\Documents\script\venv\Scripts\pythonw.exe C:\Users\tjcbb\Documents\script\live_check_script.py
	timeout /t 3 /nobreak
) else (
	echo Python Live Checker Script is already running. No action taken.
)

:: Command to run for logging debugging purposes
:: C:\Users\tjcbb\Documents\script\venv\Scripts\python.exe C:\Users\tjcbb\Documents\script\live_check_script.py
