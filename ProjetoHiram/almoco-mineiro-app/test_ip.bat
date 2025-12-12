@echo off
echo Testing IP detection...
for /f "usebackq tokens=*" %%a in (`powershell -Command "([System.Net.Dns]::GetHostAddresses([System.Net.Dns]::GetHostName()) | Where-Object AddressFamily -eq InterNetwork | Select-Object -First 1).IPAddressToString"`) do set IP=%%a
echo IP FOUND: %IP%
pause
