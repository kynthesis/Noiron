@echo off
rem Gets the newest Noiron and Noira, builds both, and puts them into a folder: update.bat C:\Tools
rem Agents can keep running, but one that is open goes on with the old Noiron until it starts again.
setlocal
if "%~1"=="" (echo usage: update.bat FOLDER& exit /b 2)
if "%~2"=="" (cd /d "%~dp0" && git pull -q --ff-only && call "%~f0" "%~f1" pulled & exit /b)
if not exist build mkdir build
if not exist build\noira\.git git clone -q --depth 1 https://github.com/Nolygon/Noira.git build\noira || exit /b 1
git -C build\noira remote set-url origin https://github.com/Nolygon/Noira.git || exit /b 1
git -C build\noira pull -q --ff-only || exit /b 1
rem Noira is private, so its first compiler comes with the GitHub sign-in of this PC. bootstrap.bat checks what it is.
for /f "tokens=2 delims==" %%v in ('findstr /b "version=" build\noira\stage0') do set "first=%%v"
if not exist "build\noira\build\stage0\noira-%first%.exe" gh release download "compiler-v%first%" --repo Nolygon/Noira --pattern noira.exe --output "build\noira\build\stage0\noira-%first%.exe" || (echo Sign in with: gh auth login& exit /b 1)
pushd build\noira
call .\bootstrap.bat || (popd & exit /b 1)
popd
rem Nothing is replaced unless both work.
copy /y build\noira\build\bootstrap\stage2.exe build\noira.exe >nul || exit /b 1
build\noira.exe test main.na || exit /b 1
build\noira.exe build main.na --out build\noiron.exe || exit /b 1
if not exist "%~1" mkdir "%~1" || exit /b 1
rem Windows keeps a program that is running from being replaced, but not from getting another name.
del /q "%~1\noira.old-*.exe" "%~1\noiron.old-*.exe" 2>nul
for %%p in (noira noiron) do (
  if exist "%~1\%%p.exe" ren "%~1\%%p.exe" "%%p.old-%random%.exe" || exit /b 1
  copy /y "build\%%p.exe" "%~1\%%p.exe" >nul || exit /b 1
  "%~1\%%p.exe" version || exit /b 1
)
