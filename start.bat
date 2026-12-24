@echo off
cd /d "%~dp0web"
if not exist node_modules call npm install
if not exist dist call npm run build
call npx vite preview --open
