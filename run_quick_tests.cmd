@echo off
setlocal
set "RESULT=2"
pushd "%~dp0" || goto finish

if not exist "tests\finance_tracker_quick.py" (
    echo Short test file is missing. Put this launcher in the Finance Tracker project folder.
    goto leave
)

python --version >nul 2>&1
if errorlevel 1 (
    echo Python was not found. Install Python or add it to PATH.
    goto leave
)

set "RUNNER=python"
python -m pytest --version >nul 2>&1
if not errorlevel 1 goto run

set "TEST_ENV=%TEMP%\finance-tracker-pytest"
set "RUNNER=%TEST_ENV%\Scripts\python.exe"
if exist "%RUNNER%" goto check_pytest
echo Preparing an isolated environment for pytest...
where uv >nul 2>&1
if errorlevel 1 (
    mkdir "%TEST_ENV%" 2>nul
    python -m venv "%TEST_ENV%"
) else (
    uv venv --seed --python 3.11 "%TEST_ENV%"
)
if errorlevel 1 goto setup_failed

:check_pytest
"%RUNNER%" -m pytest --version >nul 2>&1
if not errorlevel 1 goto run
echo Installing pytest...
"%RUNNER%" -m pip install --disable-pip-version-check pytest
if errorlevel 1 goto setup_failed

:run
echo.
echo Running Finance Tracker short tests...
"%RUNNER%" -B -X utf8 -m pytest -p no:cacheprovider -v --tb=short tests/finance_tracker_quick.py
set "RESULT=%ERRORLEVEL%"
echo.
if "%RESULT%"=="0" echo Run completed. See PASSED and SKIPPED above.
if "%RESULT%"=="1" echo One or more tests FAILED. See details above.
if %RESULT% GEQ 2 echo Test run could not complete. See details above.
goto leave

:setup_failed
echo Could not prepare pytest. See the installation error above.

:leave
popd

:finish
echo.
if /i not "%~1"=="--no-pause" pause
exit /b %RESULT%
