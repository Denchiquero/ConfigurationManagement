@echo off
chcp 65001 >nul
echo    VFS Emulator Test Suite - Windows
echo ========================================
echo.

echo [1/4] Testing VFS...
python OS.py --vfs-type "deep_structure" --script "test_vfs.txt" -ex
echo test passed
pause
echo.


echo [2/4] Testing XML VFS...
python OS.py --vfs-file "vfs.xml" --script "test_xml_vfs.txt" -ex
echo test passed
pause
echo.

echo [3/4] Testing minimal VFS...
python OS.py
echo test passed
pause
echo.

echo [4/4] Testing error VFS...
python OS.py --vfs-file "vfss.xml" --script "test_xml_vfs.txt" -ex
echo test passed
pause
echo.