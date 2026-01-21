@echo off
REM 部署脚本 - 将代码推送到GitHub (Windows版本)

set /p username="请输入您的GitHub用户名: "
set /p reponame="请输入仓库名称 (默认: stock-scoring-app): "

if "%reponame%"=="" set reponame=stock-scoring-app

set REPO=https://github.com/%username%/%reponame%.git

echo ======================================
echo   部署到: %REPO%
echo ======================================

REM 检查是否已初始化Git
if not exist ".git" (
    echo 初始化Git仓库...
    git init
) else (
    echo Git仓库已存在
)

echo.
echo 添加文件...
git add .

echo.
echo 提交更改...
git commit -m "Update - Stock Scoring Web App"

echo.
echo 设置主分支...
git branch -M main

REM 检查远程仓库是否存在
git remote get-url origin >nul 2>&1
if %errorlevel% == 0 (
    echo 更新远程仓库...
    git remote set-url origin %REPO%
) else (
    echo 添加远程仓库...
    git remote add origin %REPO%
)

echo.
echo 推送代码到GitHub...
git push -u origin main

echo.
echo ======================================
echo   代码已推送到GitHub!
echo   请前往 render.com 部署
echo   仓库地址: %REPO%
echo ======================================

pause
