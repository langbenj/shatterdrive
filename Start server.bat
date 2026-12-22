@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is needed. Get it free from https://nodejs.org and run this again. & pause & exit /b)
start "" http://localhost:8080
node server.cjs
pause
