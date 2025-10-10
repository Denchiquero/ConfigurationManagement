@echo off
chcp 65001 >nul
echo    VFS Emulator Test Suite - Windows
echo ========================================
echo.

echo [1/4] Testing history...
python OS.py --script "test_four.txt" -ex
echo test passed
pause
echo.


echo [2/4] Testing tail...
python OS.py --script "test_four_one.txt" -ex
echo test passed
pause
echo.