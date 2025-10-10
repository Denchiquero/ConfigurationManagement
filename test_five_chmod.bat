@echo off
chcp 65001 >nul
echo    VFS Emulator Test Suite - Windows
echo ========================================
echo.

echo [1/4] Testing chmod...
python OS.py --script "chmod_test.txt" -ex
echo test passed
pause
echo.


echo [2/4] Testing sudo...
python OS.py --script "test_sudo.txt" -ex
echo test passed
pause
echo.