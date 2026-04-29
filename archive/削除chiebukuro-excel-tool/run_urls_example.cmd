@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

if not exist "%SCRIPT_DIR%urls.txt" goto missing

py "%SCRIPT_DIR%chiebukuro_excel_tool.py" urls --urls "%SCRIPT_DIR%urls.txt" --i-have-permission --limit 1500 --delay-min 10 --delay-max 30 --output "%SCRIPT_DIR%chiebukuro_sexless.xlsx"
if errorlevel 1 goto failed

echo.
echo Done: "%SCRIPT_DIR%chiebukuro_sexless.xlsx"
goto end

:missing
echo urls.txt not found.
echo Put urls.txt in this folder, one URL per line.
echo.
echo Example:
echo https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/q1234567890
goto end

:failed
echo.
echo Failed.

:end
endlocal
