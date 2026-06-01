# LOF基金数据后端服务

基于 FastAPI + DuckDB 构建的 LOF 基金数据 API 服务，通过 AKShare 获取 A 股 LOF 基金数据，支持按需同步和 RESTful API 访问。

## 技术栈

- **Web 框架**: FastAPI + Uvicorn
- **数据库**: DuckDB（嵌入式，零配置，单文件）
- **数据源**: AKShare（东方财富网-天天基金网）
- **数据处理**: Pandas
- **数据验证**: Pydantic

## 项目结构

```
lofInfoBackend/
├── api_server.py        # FastAPI 主服务，API 路由定义
├── api_schemas.py       # Pydantic 数据模型定义
├── config.py            # 项目配置（DB_PATH 等）
├── data_fetcher.py      # 数据获取层（AKShare 接口封装）
├── data_processor.py    # 数据处理层（清洗、入库）
├── database.py          # 数据库管理层（DuckDB 操作）
├── db_pool.py           # 连接池（懒加载、空闲回收、线程安全）
├── main.py              # CLI 入口（定时任务、手动同步）
├── requirements.txt     # Python 依赖
├── start_api.bat        # Windows 启动脚本
├── start_api.sh         # Linux/Mac 启动脚本
├── .env.example         # 环境变量模板
├── README.md            # 后端实现文档
├── API_DOCUMENTATION.md # 前端 API 接口文档
└── lof_funds.db         # DuckDB 数据库文件（自动生成）
```

## 架构设计

```
请求流: 前端 → FastAPI(api_server) → DataProcessor → LOFDataFetcher(AKShare)
                                        ↓
                                   DatabaseManager → DuckDB(连接池)
```

### 核心模块职责

| 模块 | 职责 |
|------|------|
| `api_server.py` | API 路由、请求处理、响应格式化、生命周期管理 |
| `data_fetcher.py` | 封装 AKShare 接口，获取 LOF 基金列表、净值、持仓数据 |
| `data_processor.py` | 数据清洗（日期解析、类型转换、去百分号）、批量入库 |
| `database.py` | 建表、CRUD、基金启用/禁用、任务日志记录 |
| `db_pool.py` | 连接池管理（懒加载、空闲超时回收、线程安全） |

### 启动初始化流程

服务启动时（`startup_event`）自动执行：
1. 初始化连接池（max=3, idle_timeout=120s）
2. 创建数据库表（`create_tables`）
3. 采集 LOF 基金列表入库（`init_fund_list`，仅首次表为空时执行）

### 按需同步模式

系统采用按需同步设计：
- `lof_funds` 表的 `is_enabled` 字段控制哪些基金参与同步
- 净值/持仓同步只处理已启用的基金
- 更新基金列表只添加新基金，不删除已有数据或重置用户设置

## 数据库设计

### lof_funds - 基金基本信息

| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR PK | 基金代码 |
| fund_name | VARCHAR | 基金名称 |
| fund_type | VARCHAR | 基金类型 |
| is_enabled | BOOLEAN | 是否启用同步（默认 false） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### nav_records - 净值记录

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UBIGINT | 记录ID |
| fund_code | VARCHAR | 基金代码 |
| nav_date | DATE | 净值日期 |
| unit_nav | DOUBLE | 单位净值 |
| accumulated_nav | DOUBLE | 累计净值 |
| daily_growth_rate | DOUBLE | 日增长率(%) |
| purchase_status | VARCHAR | 申购状态 |
| redemption_status | VARCHAR | 赎回状态 |
| created_at | TIMESTAMP | 创建时间 |

### trading_records - 交易记录

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UBIGINT | 记录ID |
| fund_code | VARCHAR | 基金代码 |
| trade_date | DATE | 交易日期 |
| open_price | DOUBLE | 开盘价 |
| close_price | DOUBLE | 收盘价 |
| high_price | DOUBLE | 最高价 |
| low_price | DOUBLE | 最低价 |
| volume | DOUBLE | 成交量 |
| amount | DOUBLE | 成交额 |
| turnover_rate | DOUBLE | 换手率 |
| amplitude | DOUBLE | 振幅 |
| change_percent | DOUBLE | 涨跌幅 |
| change_amount | DOUBLE | 涨跌额 |
| created_at | TIMESTAMP | 创建时间 |

### fund_holdings - 持仓记录

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UBIGINT | 记录ID |
| fund_code | VARCHAR | 基金代码 |
| report_date | DATE | 报告日期 |
| holding_type | VARCHAR | 类型(stock/bond) |
| security_code | VARCHAR | 证券代码 |
| security_name | VARCHAR | 证券名称 |
| holding_shares | DOUBLE | 持仓数量 |
| holding_market_value | DOUBLE | 持仓市值 |
| nav_ratio | DOUBLE | 占净值比例(%) |
| industry | VARCHAR | 所属行业 |
| created_at | TIMESTAMP | 创建时间 |

### task_logs - 任务日志

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UBIGINT | 日志ID |
| task_name | VARCHAR | 任务名称 |
| task_type | VARCHAR | 任务类型 |
| status | VARCHAR | 状态(running/completed/failed) |
| message | VARCHAR | 消息 |
| records_processed | INTEGER | 处理记录数 |
| started_at | TIMESTAMP | 开始时间 |
| completed_at | TIMESTAMP | 完成时间 |
| duration_seconds | DOUBLE | 耗时(秒) |
| triggered_by | VARCHAR | 触发方式(system/manual) |
| created_at | TIMESTAMP | 创建时间 |

## 连接池配置

DuckDB 是嵌入式数据库，连接开销小，连接池采用轻量级设计：

- **懒加载**: 不预创建连接，启动时零内存占用
- **按需创建**: 有请求时才创建连接
- **空闲回收**: 超过 idle_timeout 后自动关闭空闲连接
- **线程安全**: 支持并发访问

当前配置: `max_connections=3, idle_timeout=120s`

可通过 `GET /api/v1/pool-status` 监控连接池状态。

## 数据源

使用 [AKShare](https://github.com/akfamily/akshare) 获取数据，主要接口：

| 用途 | AKShare 接口 | 说明 |
|------|-------------|------|
| LOF 基金列表 | `fund_lof_spot_em()` | 获取所有 LOF 基金实时行情 |
| 基金净值 | `fund_etf_fund_info_em()` | 获取场内基金净值历史 |
| 基金交易 | `fund_etf_hist_em()` | 获取二级市场交易数据 |
| 股票持仓 | `fund_portfolio_hold_em()` | 获取季度股票持仓 |
| 债券持仓 | `fund_portfolio_bond_hold_em()` | 获取季度债券持仓 |

## 部署

### 本地开发

```bash
pip install -r requirements.txt
python api_server.py
```

服务启动在 `http://localhost:8000`，交互式文档在 `/docs`。

### 生产部署

**Gunicorn + Uvicorn:**
```bash
gunicorn api_server:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Docker:**
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 安全建议

- 生产环境限制 CORS 允许的域名
- 添加 API 认证（Token/JWT）
- 启用 HTTPS（Nginx + Let's Encrypt）
- 添加速率限制

## CLI 命令

| 命令 | 说明 |
|------|------|
| `python main.py init` | 初始化数据库 |
| `python main.py list` | 列出所有基金 |
| `python main.py list --enabled` | 列出已启用的基金 |
| `python main.py enable --codes 159972` | 启用基金同步 |
| `python main.py disable --codes 159972` | 禁用基金同步 |
| `python main.py sync-nav` | 同步净值数据 |
| `python main.py sync-holdings` | 同步持仓数据 |
| `python main.py update-list` | 更新基金列表 |
| `python main.py stats` | 显示数据统计 |
| `python main.py logs` | 查看任务日志 |
| `python main.py schedule` | 启动定时任务 |

### 定时任务

| 任务 | 执行时间 | 说明 |
|------|---------|------|
| 更新基金列表 | 每周一 02:00 | 添加新基金，保留用户设置 |
| 同步净值数据 | 周一至周五 20:00 | 同步已启用基金的净值 |
| 同步持仓数据 | 每周日 03:00 | 同步已启用基金的持仓 |

## 数据备份

直接复制 `lof_funds.db` 文件即可，DuckDB 是单文件数据库。

## 许可证

MIT License
