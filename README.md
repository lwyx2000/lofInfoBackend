# LOF基金数据同步工具 (DuckDB版)

这是一个按需同步的A股LOF基金数据获取工具，使用DuckDB作为数据存储。用户可以指定需要同步的基金，系统会定期自动更新数据。

## 功能特性

- ✅ **按需同步** - 用户选择需要同步的基金，避免不必要的数据抓取
- ✅ **基金列表管理** - 1457+只场内基金，支持启用/禁用同步
- ✅ **每日净值数据** - 单位净值、累计净值、日增长率
- ✅ **历史持仓信息** - 股票持仓、债券持仓（季度更新）
- ✅ **任务日志** - 记录所有任务执行情况（手动/自动）
- ✅ **DuckDB数据库** - 轻量级、高性能、零配置
- ✅ **定时任务** - 自动更新基金列表、净值和持仓
- ✅ **手动触发接口** - 所有同步操作支持手动执行

## 为什么使用DuckDB？

- **零配置**：无需安装和配置数据库服务器
- **轻量级**：单个文件数据库，便于携带和备份
- **高性能**：分析型查询性能优异
- **兼容SQL**：支持标准SQL语法
- **易于集成**：只需一个pip包即可使用

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python main.py init
```

这会自动：
- 创建数据库表
- 导入1457+只基金到列表（默认全部禁用）

### 3. 选择需要同步的基金

```bash
# 查看所有基金
python main.py list

# 按关键词搜索
python main.py list --keyword 招商

# 启用需要同步的基金
python main.py enable --codes 159972 159816

# 查看已启用的基金
python main.py list --enabled
```

### 4. 同步数据

```bash
# 同步已启用基金的净值数据
python main.py sync-nav

# 同步已启用基金的持仓数据
python main.py sync-holdings

# 更新基金列表（添加新基金）
python main.py update-list
```

### 5. 查看统计和日志

```bash
# 查看数据统计
python main.py stats

# 查看任务执行日志
python main.py logs
```

### 6. 启动定时任务（可选）

```bash
python main.py schedule
```

## 命令参考

| 命令 | 说明 |
|------|------|
| `python main.py init` | 初始化数据库 |
| `python main.py stats` | 显示数据统计 |
| `python main.py list` | 列出所有基金 |
| `python main.py list --enabled` | 列出已启用的基金 |
| `python main.py list --keyword 招商` | 按关键词搜索 |
| `python main.py enable --codes 159972` | 启用基金同步 |
| `python main.py disable --codes 159972` | 禁用基金同步 |
| `python main.py sync-nav` | 同步净值数据 |
| `python main.py sync-holdings` | 同步持仓数据 |
| `python main.py update-list` | 更新基金列表 |
| `python main.py logs` | 查看任务日志 |
| `python main.py schedule` | 启动定时任务 |

## 定时任务说明

| 任务 | 执行时间 | 说明 |
|------|---------|------|
| 更新基金列表 | 每周一 02:00 | 添加新基金，保留用户设置 |
| 同步净值数据 | 周一至周五 20:00 | 同步已启用基金的净值 |
| 同步持仓数据 | 每周日 03:00 | 同步已启用基金的持仓 |

## 设计特点

### 按需同步模式

本系统采用**按需同步**的设计：
1. 维护一个LOF基金列表，包含`is_enabled`字段
2. 用户通过`enable/disable`命令选择需要同步的基金
3. 数据同步操作只处理已启用的基金
4. 更新基金列表时不会删除已有数据或重置用户设置

### 任务日志

所有任务执行都会记录到`task_logs`表：
- 任务名称和类型
- 执行状态（running/completed/failed）
- 处理的记录数
- 开始/完成时间和耗时
- 触发方式（system/manual）

## 数据库结构

### lof_funds - 基金列表
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR | 基金代码（主键） |
| fund_name | VARCHAR | 基金名称 |
| fund_type | VARCHAR | 基金类型 |
| is_enabled | BOOLEAN | 是否启用同步 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### task_logs - 任务日志
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UBIGINT | 日志ID |
| task_name | VARCHAR | 任务名称 |
| task_type | VARCHAR | 任务类型 |
| status | VARCHAR | 状态 |
| records_processed | INTEGER | 处理记录数 |
| started_at | TIMESTAMP | 开始时间 |
| completed_at | TIMESTAMP | 完成时间 |
| duration_seconds | DOUBLE | 耗时(秒) |
| triggered_by | VARCHAR | 触发方式 |

### nav_records - 净值记录
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR | 基金代码 |
| nav_date | DATE | 净值日期 |
| unit_nav | DOUBLE | 单位净值 |
| accumulated_nav | DOUBLE | 累计净值 |
| daily_growth_rate | DOUBLE | 日增长率(%) |

### fund_holdings - 持仓记录
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR | 基金代码 |
| report_date | DATE | 报告日期 |
| holding_type | VARCHAR | 类型(stock/bond) |
| security_code | VARCHAR | 证券代码 |
| security_name | VARCHAR | 证券名称 |
| nav_ratio | DOUBLE | 占净值比例(%) |

## 项目结构

```
lofInfo/
├── .env.example          # 环境配置模板
├── .gitignore           # Git忽略文件
├── requirements.txt     # Python依赖
├── config.py           # 配置文件
├── data_fetcher.py     # 数据获取模块
├── database.py         # DuckDB数据库管理
├── data_processor.py   # 数据处理和入库
├── main.py            # 主程序入口
├── README.md          # 完整文档
├── QUICKSTART.md      # 快速开始指南
├── USAGE.md           # 详细使用说明
├── SUMMARY.md         # 项目总结
├── lof_funds.db       # DuckDB数据库文件（自动生成）
└── logs/              # 日志目录（自动创建）
```

## 数据来源

本工具使用 [AKShare](https://github.com/akfamily/akshare) 作为数据源，基于东方财富网-天天基金网的公开数据。

## 注意事项

1. **首次运行**：先执行 `python main.py init` 初始化
2. **选择基金**：使用 `enable` 命令选择需要同步的基金
3. **数据备份**：直接复制 `lof_funds.db` 文件即可
4. **网络请求**：数据获取需要联网
5. **定时任务**：建议使用 `nohup` 或后台运行

## 常见问题

### Q: 如何只同步特定的基金？
A: 使用 `enable` 命令启用需要的基金，然后执行 `sync-nav` 只会同步已启用的基金。

### Q: 更新基金列表会删除我的设置吗？
A: 不会。`update-list` 只添加新基金，不会修改已有基金的 `is_enabled` 状态。

### Q: 如何查看任务执行历史？
A: 使用 `python main.py logs` 查看任务日志。

### Q: 如何备份数据？
A: 直接复制 `lof_funds.db` 文件即可，DuckDB是单文件数据库。

## 许可证

MIT License - 自由使用、修改和分发
