@echo off
setlocal
cd /d "%~dp0"
set LOG=phase2_validation_log.txt
 echo Atlas.ai Phase 2 validation > "%LOG%"
 echo Date: %DATE% %TIME%>> "%LOG%"
 echo.>> "%LOG%"
 echo [1/5] Python version>> "%LOG%"
 py -3.11 --version >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 echo.>> "%LOG%"
 echo [2/5] Automated tests>> "%LOG%"
 py -3.11 -m pytest -q >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 echo.>> "%LOG%"
 echo [3/5] Compile check>> "%LOG%"
 py -3.11 -m compileall -q app.py lode tests benchmarks >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 echo PASS>> "%LOG%"
 echo.>> "%LOG%"
 echo [4/5] Structural benchmarks BM001-BM006>> "%LOG%"
 py -3.11 -m benchmarks.run_benchmarks >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 echo.>> "%LOG%"
 echo [5/5] Mosley and optional OpenSees comparisons>> "%LOG%"
 py -3.11 -m benchmarks.mosley_example_7_6_7_7 >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 py -3.11 -m benchmarks.run_opensees_comparison >> "%LOG%" 2>&1
 if errorlevel 1 goto fail
 echo.>> "%LOG%"
 echo Validation commands completed. Review statuses in the log; REVIEW_REQUIRED and NOT_RUN are not PASS.>> "%LOG%"
 echo Log saved to %LOG%
 pause
 exit /b 0
:fail
 echo.>> "%LOG%"
 echo FAILED: see the preceding error in %LOG%.>> "%LOG%"
 echo Validation failed. See %LOG%
 pause
 exit /b 1
