# 价值投资选股评分系统 - Web应用

基于本杰明·格雷厄姆价值投资理念的股票评分系统网页版。

## 功能特性

- 上传CSV文件进行批量股票评分
- 实时显示评分结果和投资建议
- 支持结果导出为CSV
- 响应式设计，支持桌面和移动设备
- 纯无状态处理，无需数据库

## 技术栈

- **后端**: Python Flask
- **前端**: HTML + CSS + JavaScript + Bootstrap 5
- **评分逻辑**: 复用 stock_scoring.py

## 项目结构

```
choose/
├── app.py              # Flask后端应用
├── stock_scoring.py    # 评分核心逻辑
├── templates/
│   └── index.html      # 前端页面
├── static/
│   ├── style.css       # 样式表
│   └── app.js         # 前端JavaScript
├── uploads/           # 临时上传目录（自动创建）
└── requirements.txt   # Python依赖
```

## 本地运行

### 1. 安装依赖

```bash
pip install flask werkzeug pandas numpy
```

或使用 requirements.txt:

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动。

### 3. 使用应用

1. 打开浏览器访问 http://localhost:5000
2. 点击或拖拽上传CSV文件
3. 查看评分结果
4. 可选：导出结果为CSV

## CSV文件格式要求

CSV文件应包含以下列（支持中英文列名）：

| 中文列名 | 英文列名 | 说明 |
|---------|---------|------|
| 公司名称 | company_name | 公司名称 |
| 当前股价 | stock_price | 当前股价 |
| 市值 | market_cap | 市值 |
| 总股本 | total_shares | 总股本 |
| 市盈率(P/E) | pe_ratio | 市盈率 |
| 市净率(P/B) | pb_ratio | 市净率 |
| 息税前利润(EBIT) | ebit | 息税前利润 |
| 净利润 | net_income | 净利润 |
| 投入资本 | invested_capital | 投入资本 |
| 税率 | tax_rate | 税率 |
| 总债务 | total_debt | 总债务 |
| 总负债 | total_liabilities | 总负债 |
| 利息费用 | interest_expense | 利息费用 |
| 流动资产 | current_assets | 流动资产 |
| 流动负债 | current_liabilities | 流动负债 |
| 现金及现金等价物 | cash_equivalents | 现金及现金等价物 |
| 短期投资 | short_term_investments | 短期投资 |
| 经营现金流 | operating_cash_flow | 经营现金流 |
| 总资产 | total_assets | 总资产 |

## 评分标准

总分100分，包含以下指标：

| 指标 | 分值 | 通过条件 |
|-----|------|---------|
| 适度的市盈率 | 10 | P/E ≤ 15 |
| 合理的市净率 | 10 | P/B ≤ 1.5 或 P/E×P/B ≤ 22.5 |
| 盈利稳定性(ROIC) | 5 | ROIC > 10% |
| 适度的负债水平 | 10 | 总债务 ≤ 净流动资产 |
| 更严格的负债水平 | 10 | 资产负债率 ≤ 50% |
| 充足的流动性 | 10 | 流动比率 ≥ 2.0 |
| 买入价格条件(NCAV) | 15 | 股价 ≤ (2/3)×(NCAV/总股本) |
| 理想情况(现金>市值) | 20 | 现金+短期投资 > 市值 |
| 利息保障倍数 | 5 | EBIT/利息费用 ≥ 3 |
| 自由现金流 | 5 | 经营现金流 > 净利润 |

## 投资建议

- **总分 ≥ 100**: 强烈建议关注（接近格雷厄姆理想股）
- **80 ≤ 总分 < 100**: 具备一定安全边际，可进一步研究
- **总分 < 80**: 不符合格雷厄姆价值投资标准，谨慎投资

## 部署选项

### 方案1: 使用 Render 部署

1. 创建 `requirements.txt`:
```
flask==2.3.3
werkzeug==2.3.7
pandas==2.0.3
numpy==1.24.3
gunicorn==21.2.0
```

2. 创建 `.gitignore`:
```
uploads/
*.pyc
__pycache__/
.venv/
```

3. 推送代码到 GitHub

4. 在 Render 创建新的 Web Service，选择 Python，连接 GitHub 仓库

5. 设置构建命令和启动命令:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`

### 方案2: 使用 Vercel + Render

1. 前端部署到 Vercel（静态文件）
2. 后端部署到 Render（API服务）
3. 配置CORS连接前后端

### 方案3: 使用 Docker 部署

创建 `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p uploads

EXPOSE 5000

CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
```

构建并运行:
```bash
docker build -t stock-scoring .
docker run -p 5000:5000 stock-scoring
```

## 安全特性

- 文件类型限制：仅接受 .csv 文件
- 文件大小限制：最大 5MB
- 文件名安全处理：使用 secure_filename 防止路径遍历
- 临时文件清理：处理完成后自动删除上传文件
- HTML转义：防止XSS攻击

## API接口

### POST /api/score

上传CSV文件并获取评分结果

**请求**: multipart/form-data
- file: CSV文件

**响应**: JSON
```json
{
  "success": true,
  "results": [
    {
      "stock_code": "600519.SH",
      "stock_name": "贵州茅台",
      "total_score": 85,
      "max_score": 100,
      "investment_advice": "具备一定安全边际，可进一步研究",
      "is_ideal": false,
      "scores": [...]
    }
  ]
}
```

### POST /api/export

导出评分结果为CSV

**请求**: application/json
- results: 评分结果数组

**响应**: CSV文件下载

## 许可证

基于本杰明·格雷厄姆价值投资理念开发，仅供学习和研究使用。
