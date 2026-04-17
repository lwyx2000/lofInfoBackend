# 快速开始指南

## 项目概述

本项目是一个A股LOF基金数据获取工具，使用DuckDB作为数据存储，可以获取：
- ✅ 所有LOF基金列表（1457+只场内基金）
- ✅ 每日净值数据（单位净值、累计净值、日增长率）
- ✅ 二级市场交易数据（开盘价、收盘价、成交量、换手率等）
- ✅ 历史持仓信息（股票持仓、债券持仓）
- ✅ 基金基本信息

## 快速使用

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置（可选）

复制配置文件模板：
```bash
cp .env.example .env
```

编辑 `.env` 文件（可选，有默认值）：
```env
DB_PATH=lof_funds.db
```

> **注意**：DuckDB无需安装数据库服务器，数据库文件会自动创建。

### 3. 初始化数据库表

```bash
python main.py init
```

这会在当前目录创建 `lof_funds.db` 数据库文件。

### 4. 开始同步数据

**全量同步（推荐首次运行）：**
```bash
python main.py sync
```

**仅同步净值数据：**
```bash
python main.py sync-nav
```

**仅同步交易数据：**
```bash
python main.py sync-trading
```

### 5. 查询数据

**查询基金列表：**
```bash
python main.py query-funds --keyword "招商" --limit 20
```

**查询基金净值：**
```bash
python main.py query-nav --code 161725 --days 30
```

**查询基金持仓：**
```bash
python main.py query-holdings --code 161725
```

**显示数据统计：**
```bash
python main.py stats
```

### 6. 启动定时任务

每天自动更新数据：
```bash
python main.py schedule
```

## 测试数据获取功能

运行测试脚本验证数据获取是否正常：
```bash
python test_data.py
```

预期输出：
```
测试结果汇总
============================================================
LOF基金列表              ✅ 通过
基金净值数据               ✅ 通过
基金交易数据               ✅ 通过
============================================================
总计: 3/3 测试通过
```

## 直接使用Python代码

你也可以直接在Python代码中使用：

```python
from data_fetcher import LOFDataFetcher
from database import DatabaseManager

# 创建数据获取器
fetcher = LOFDataFetcher()

# 获取所有LOF基金列表
lof_list = fetcher.get_lof_list()
print(f"共 {len(lof_list)} 只LOF基金")

# 获取单只基金净值
nav_data = fetcher.get_daily_nav("161725")
print(nav_data.tail())

# 获取交易数据
trading_data = fetcher.get_daily_trading("161725")
print(trading_data.tail())

# 使用数据库查询
db = DatabaseManager()
funds = db.query_funds(keyword="招商", limit=10)
print(funds)
nav = db.query_nav("161725", days=30)
print(nav)
db.close()
```

## 数据说明

### LOF基金列表
- 数据来源：东方财富网-天天基金网
- 包含字段：基金代码、基金简称、类型、单位净值、累计净值、市价、折价率等
- 当前共1457只场内交易基金

### 净值数据
- 更新频率：每个交易日
- 包含字段：净值日期、单位净值、累计净值、日增长率、申购状态、赎回状态

### 交易数据
- 更新频率：实时（交易时段）
- 包含字段：日期、开盘、收盘、最高、最低、成交量、成交额、涨跌幅、涨跌额、振幅、换手率

### 持仓数据
- 更新频率：季度报告
- 包含字段：证券代码、证券名称、持仓数量、持仓市值、占净值比例、所属行业

## 注意事项

1. **首次运行**：建议先执行 `python main.py sync` 进行全量同步，可能需要较长时间
2. **网络请求**：数据获取需要联网，请确保网络连接正常
3. **请求频率**：程序已内置延迟机制，避免过于频繁的请求
4. **数据备份**：直接复制 `lof_funds.db` 文件即可备份所有数据
5. **定时任务**：建议在交易日结束后（如20:00）执行数据同步

## 常见问题

### Q: 如何只获取LOF基金（不包括ETF）？
A: LOF基金代码通常以16开头，你可以在查询时过滤：
```python
lof_funds = lof_list[lof_list['基金代码'].str.startswith('16')]
```

### Q: 数据更新频率是多少？
A: 
- 净值数据：每个交易日更新
- 交易数据：实时
- 持仓数据：每季度更新

### Q: 如何获取特定时间段的数据？
A: 在调用时指定日期范围：
```python
nav_data = fetcher.get_daily_nav("161725", start_date="20250101", end_date="20251231")
```

### Q: DuckDB数据库文件在哪里？
A: 默认在当前目录下的 `lof_funds.db` 文件，可以在 `.env` 中修改路径。

### Q: 如何备份数据？
A: 直接复制 `lof_funds.db` 文件即可，DuckDB是单文件数据库。

### Q: 如何查看数据库内容？
A: 可以使用Python代码查询：
```python
import duckdb
conn = duckdb.connect('lof_funds.db')
print(conn.execute('SELECT COUNT(*) FROM lof_funds').fetchall())
conn.close()
```

## 技术支持

如有问题，请查看日志文件：
```bash
# Windows
type logs\lof_data.log

# Linux/Mac
tail -f logs/lof_data.log
```

## 许可证

MIT License - 自由使用、修改和分发
