@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

if not exist "%SCRIPT_DIR%search_results.txt" goto missing

py "%SCRIPT_DIR%chiebukuro_excel_tool.py" extract-urls --input "%SCRIPT_DIR%search_results.txt" --output "%SCRIPT_DIR%urls.txt" --limit 2000
if errorlevel 1 goto failed

echo.
echo Done: "%SCRIPT_DIR%urls.txt"
goto end

:missing
echo search_results.txt not found.
echo Put HTML or text with question_detail URLs in this folder.
echo.
echo Example line:
echo https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/q13259788823
goto end

:failed
echo.
echo Failed.

:end
endlocal
