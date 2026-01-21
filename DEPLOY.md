# 部署指南 - 价值投资选股评分系统

本文档指导您将应用部署到云端，让任何人都能访问使用。

---

## 快速部署 - Render（推荐，免费）

Render 是一个简单的云平台，提供免费的 Web 服务托管。

### 步骤 1: 准备代码

确保您的项目包含以下文件：

```
choose/
├── app.py              # Flask后端
├── stock_scoring.py    # 评分逻辑
├── Procfile            # Render启动配置
├── requirements.txt     # Python依赖
├── templates/
│   └── index.html      # 前端页面
├── static/
│   ├── style.css       # 样式
│   └── app.js         # JavaScript
└── .gitignore         # Git忽略文件
```

### 步骤 2: 创建 GitHub 仓库

1. 登录 [GitHub.com](https://github.com)
2. 点击右上角 `+` → `New repository`
3. 仓库名称：`stock-scoring-app`（或您喜欢的名称）
4. 选择 `Public`（公开）或 `Private`（私有）
5. 点击 `Create repository`

### 步骤 3: 推送代码到 GitHub

在 `choose` 文件夹下打开命令提示符/PowerShell：

```bash
# 初始化Git仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit - Stock Scoring App"

# 重命名主分支为main（如果需要）
git branch -M main

# 添加远程仓库
git remote add origin https://github.com/你的用户名/stock-scoring-app.git

# 推送代码
git push -u origin main
```

### 步骤 4: 在 Render 部署

1. 访问 [render.com](https://render.com) 并注册/登录
2. 点击右上角 `+` → `New Web Service`
3. 点击 `Build and deploy from a Git repository`
4. 授权 Render 访问您的 GitHub
5. 选择刚创建的 `stock-scoring-app` 仓库
6. 配置服务：
   - **Name**: `stock-scoring-app`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
7. 点击 `Create Web Service`

### 步骤 5: 等待部署

Render 会自动构建和部署应用，大约 2-5 分钟。

部署完成后，您会获得一个公开的 URL，例如：
`https://stock-scoring-app.onrender.com`

---

## 备选部署方案

### 方案 A: Railway（免费）

[Railway](https://railway.app) 也是免费部署的好选择。

**步骤：**
1. 访问 railway.app 并登录
2. 点击 `New Project` → `Deploy from GitHub repo`
3. 选择您的仓库
4. Railway 会自动检测 Python 应用并配置
5. 点击 `Deploy`

### 方案 B: Vercel（免费）

**注意**: Vercel 主要用于前端，需要额外配置后端。

1. 访问 [vercel.com](https://vercel.com) 并登录
2. 点击 `Add New...` → `Project`
3. 导入您的 GitHub 仓库
4. Vercel 会检测到 Python 并自动配置
5. 点击 `Deploy`

### 方案 C: PythonAnywhere（免费额度）

[PythonAnywhere](https://www.pythonanywhere.com) 提供免费额度。

**步骤：**
1. 注册 PythonAnywhere 账户
2. 创建 Web 应用
3. 上传代码或从 GitHub 导入
4. 配置 WSGI 和虚拟环境
5. 部署

### 方案 D: Fly.io（免费额度）

```bash
# 安装 Fly CLI
curl -L https://fly.io/install.sh | sh

# 登录
flyctl auth login

# 初始化项目
flyctl launch

# 部署
flyctl deploy
```

---

## 生产环境配置说明

### 环境变量

在部署平台上可以设置以下环境变量：

| 变量名 | 值 | 说明 |
|-------|------|------|
| FLASK_DEBUG | False | 生产环境必须设为False |
| PORT | 5000 | 服务端口（通常由平台自动设置） |

### Procfile 说明

```
web: gunicorn app:app --log-file -
```

- `web`: 表示这是一个Web服务
- `gunicorn app:app`: 使用gunicorn运行Flask应用
- `--log-file -`: 将日志输出到stdout

---

## 文件上传说明

应用已配置以下限制：

- **文件类型**: 仅 .csv
- **文件大小**: 最大 5MB
- **临时文件**: 处理后自动删除

---

## 部署后测试

1. 访问您的应用 URL
2. 上传测试 CSV 文件
3. 查看评分结果
4. 测试导出功能

---

## 域名绑定（可选）

如果想在部署后绑定自定义域名：

### Render
1. 进入项目设置
2. 点击 `Domains`
3. 添加自定义域名
4. 配置 DNS 指向 Render

### Vercel
1. 进入项目设置
2. 点击 `Domains`
3. 添加域名并按提示配置 DNS

---

## 故障排查

### 问题 1: 构建失败

**检查:**
- `requirements.txt` 格式是否正确
- Python 版本是否兼容
- 代码是否有语法错误

### 问题 2: 应用启动失败

**检查:**
- `Procfile` 格式是否正确
- 启动命令是否正确
- 端口配置是否正确

### 问题 3: 文件上传失败

**检查:**
- 文件大小是否超过限制
- 文件格式是否为 CSV
- 浏览器控制台是否有错误信息

### 问题 4: 页面无法访问

**检查:**
- 部署是否成功完成
- URL 是否正确
- 防火墙是否阻止访问

---

## 成本说明

| 平台 | 免费额度 | 超出费用 |
|------|---------|---------|
| Render | 750 小时/月（Web） | ~$7/月起 |
| Railway | $5 免费额度 | 按使用计费 |
| Vercel | 无限 | 按使用计费 |
| PythonAnywhere | 1个Web应用 | ~$5/月起 |

---

## 安全建议

1. **保持依赖更新**: 定期运行 `pip install --upgrade -r requirements.txt`
2. **监控日志**: 定期查看平台日志检查异常
3. **HTTPS**: 所有推荐平台都自动提供 HTTPS
4. **输入验证**: 应用已实现文件类型和大小验证

---

## 需要帮助？

- Render 文档: https://render.com/docs
- Flask 文档: https://flask.palletsprojects.com/
- Gunicorn 文档: https://docs.gunicorn.org/

祝您部署顺利！
