@echo off
echo ====================================
echo    Shell Emulator Test Script
echo ====================================
echo.

echo [1] Testing with startup script and VFS debug info
python OS.py --vfs "C:\my_vfs\config.json" --script test_script.txt --exit-after-script True
echo.
pause

echo [2] Testing with startup script only
python OS.py --script test_script.txt --exit-after-script True
echo.
pause

echo [3] Testing error handling (should stop on error)
python OS.py --script test_error.txt --exit-after-script True
echo.
pause

echo [4] Testing with VFS debug info only
python OS.py --vfs "debug_vfs_path.json" --exit-after-script True
echo.
pause

echo [5] Testing interactive mode (no parameters)
python OS.py --exit-after-script True
echo.
pause

echo [6] Testing help message
python OS.py --help --exit-after-script
echo.
pause

echo ====================================
echo    All tests completed!
echo ====================================
pause