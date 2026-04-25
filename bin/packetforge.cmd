@echo off
:: packetforge launcher (in-repo). Use scripts\install.ps1 to materialize a
:: home-anchored copy under %APP_HOME% (defaults to %USERPROFILE%\.packetforge).
setlocal
set HERE=%~dp0
set REPO_ROOT=%HERE%..
set PYTHONPATH=%REPO_ROOT%\src;%PYTHONPATH%
python -m packetforge.cli %*
