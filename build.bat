@echo off
setlocal

echo Entering virtual environment...
call ..\..\.venv1\Scripts\activate

echo Building Universal Calculator 1.0...
pyinstaller "Universal calculator 1.0.py" ^
    --noconsole ^
    --onefile ^
    --distpath "D:\Python works\Universal calculator" ^
    --name "UniversalCalculator_1.0"

echo Done!
pause
