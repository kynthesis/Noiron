@echo off
rem Gets the newest Noiron and Noira, builds both, and puts them into a folder: update.bat C:\Tools
rem Agents can keep running, but one that is open goes on with the old Noiron until it starts again.
setlocal
if "%~1"=="" (echo usage: update.bat FOLDER& exit /b 2)
if "%~2"=="" (cd /d "%~dp0" && git pull -q --ff-only && call "%~f0" "%~f1" pulled & exit /b)
if not exist build mkdir build
if exist build\noira\.git (git -C build\noira pull -q --ff-only) else (git clone -q --depth 1 https://github.com/Noiraverse/Noira.git build\noira)
if errorlevel 1 exit /b 1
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
