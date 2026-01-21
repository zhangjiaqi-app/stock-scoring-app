#!/bin/bash
# 部署脚本 - 将代码推送到GitHub

# 提示用户输入GitHub用户名
read -p "请输入您的GitHub用户名: " username
read -p "请输入仓库名称 (默认: stock-scoring-app): " reponame
reponame=${reponame:-stock-scoring-app}

# 仓库名称
REPO="https://github.com/${username}/${reponame}.git"

echo "======================================"
echo "  部署到: $REPO"
echo "======================================"

# 初始化Git仓库
if [ ! -d ".git" ]; then
    echo "初始化Git仓库..."
    git init
else
    echo "Git仓库已存在"
fi

# 添加所有文件
echo "添加文件..."
git add .

# 提交
echo "提交更改..."
git commit -m "Update - Stock Scoring Web App"

# 重命名主分支
git branch -M main

# 添加远程仓库
if git remote get-url origin > /dev/null 2>&1; then
    echo "更新远程仓库..."
    git remote set-url origin "$REPO"
else
    echo "添加远程仓库..."
    git remote add origin "$REPO"
fi

# 推送代码
echo "推送代码到GitHub..."
git push -u origin main

echo ""
echo "======================================"
echo "  代码已推送到GitHub!"
echo "  请前往 render.com 部署"
echo "  仓库地址: $REPO"
echo "======================================"
