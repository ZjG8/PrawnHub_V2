@echo off
setlocal
set "DEMO_DIR=%~dp0"
set "PROJECT_ROOT=%DEMO_DIR%..\.."
set "BUILD_DIR=%DEMO_DIR%build"

if not exist "%PROJECT_ROOT%\app\src\main\java\com\example\prawnhub_v2\VerifiedEndpointRangeModel.java" (
  set "PROJECT_ROOT=%DEMO_DIR%..\..\AndroidStudioProjects\PrawnHub_V2"
)
if not exist "%PROJECT_ROOT%\app\src\main\java\com\example\prawnhub_v2\VerifiedEndpointRangeModel.java" (
  echo Could not locate the PrawnHub project source containing VerifiedEndpointRangeModel.java.
  exit /b 1
)

if not exist "%DEMO_DIR%assets\endpoint_range_rf_v1.manifest.properties" (
  echo Missing demo model assets. Restore the assets folder before running.
  exit /b 1
)
if not exist "%BUILD_DIR%" mkdir "%BUILD_DIR%"

javac -encoding UTF-8 -d "%BUILD_DIR%" "%PROJECT_ROOT%\app\src\main\java\com\example\prawnhub_v2\VerifiedEndpointRangeModel.java" "%DEMO_DIR%Main.java"
if errorlevel 1 exit /b %errorlevel%

java -cp "%BUILD_DIR%" Main "%DEMO_DIR%assets"
endlocal
