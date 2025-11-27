@echo off
echo Checking for Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Node.js is not installed!
    echo Please install it using: winget install -e --id OpenJS.NodeJS.LTS
    echo Or download from https://nodejs.org/
    echo After installation, RESTART your terminal.
    pause
    exit /b 1
)

echo Node.js found. Installing dependencies...
cd "ui(poem-finder)"
call npm install
if %errorlevel% neq 0 (
    echo Error installing dependencies.
    pause
    exit /b 1
)

echo Starting UI...
npm run dev
