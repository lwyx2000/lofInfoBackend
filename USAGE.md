# LOF基金数据同步工具 - 使用说明

## 系统架构

本系统采用**按需同步**的设计模式：
1. 维护一个LOF基金列表，用户可以选择需要同步的基金
2. 只对已启用的基金进行净值和持仓数据同步
3. 所有任务执行都有日志记录

## 快速开始

### 1. 初始化

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化数据库（自动导入基金列表）
python main.py init
```

### 2. 查看和选择基金

```bash
# 查看所有基金
python main.py list

# 按关键词搜索
python main.py list --keyword 招商

# 查看已启用的基金
python main.py list --enabled
```

### 3. 启用需要同步的基金

```bash
# 启用单只基金
python main.py enable --codes 159972

# 启用多只基金
python main.py enable --codes 159972 159816 159649

# 禁用基金
python main.py disable --codes 159972
```

### 4. 同步数据

```bash
# 手动同步净值数据（仅同步已启用的基金）
python main.py sync-nav

# 手动同步持仓数据
python main.py sync-holdings

# 更新基金列表（添加新上市的基金）
python main.py update-list
```

### 5. 查看统计和日志

```bash
# 查看数据统计
python main.py stats

# 查看任务执行日志
python main.py logs

# 查看更多日志
python main.py logs --limit 50
```

### 6. 启动定时任务

```bash
python main.py schedule
```

## 定时任务说明

| 任务 | 执行时间 | 说明 |
|------|---------|------|
| 更新基金列表 | 每周一 02:00 | 添加新基金，保留用户设置 |
| 同步净值数据 | 周一至周五 20:00 | 同步已启用基金的净值 |
| 同步持仓数据 | 每周日 03:00 | 同步已启用基金的持仓 |

## 命令参考

### init - 初始化数据库
```bash
python main.py init
```
- 创建数据库表
- 导入基金列表（如果为空）
- 所有基金默认禁用状态

### stats - 显示统计
```bash
python main.py stats
```
显示：
- 基金总数
- 已启用基金数
- 净值记录数
- 交易记录数
- 持仓记录数

### list - 列出基金
```bash
# 所有基金
python main.py list

# 已启用的基金
python main.py list --enabled

# 按关键词搜索
python main.py list --keyword 招商
```

### enable - 启用基金同步
```bash
python main.py enable --codes 159972 159816
```

### disable - 禁用基金同步
```bash
python main.py disable --codes 159972
```

### sync-nav - 同步净值数据
```bash
# 手动触发（记录为manual）
python main.py sync-nav

# 定时任务触发（记录为system）
# 自动在周一至周五20:00执行
```

### sync-holdings - 同步持仓数据
```bash
# 手动触发
python main.py sync-holdings
```

### update-list - 更新基金列表
```bash
# 手动更新（添加新基金）
python main.py update-list
```

### logs - 查看任务日志
```bash
# 最近20条
python main.py logs

# 最近50条
python main.py logs --limit 50
```

### schedule - 启动定时任务
```bash
python main.py schedule
```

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
| status | VARCHAR | 状态(running/completed/failed) |
| message | VARCHAR | 消息 |
| records_processed | INTEGER | 处理记录数 |
| started_at | TIMESTAMP | 开始时间 |
| completed_at | TIMESTAMP | 完成时间 |
| duration_seconds | DOUBLE | 耗时(秒) |
| triggered_by | VARCHAR | 触发方式(system/manual) |

### nav_records - 净值记录
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR | 基金代码 |
| nav_date | DATE | 净值日期 |
| unit_nav | DOUBLE | 单位净值 |
| accumulated_nav | DOUBLE | 累计净值 |
| daily_growth_rate | DOUBLE | 日增长率 |

### fund_holdings - 持仓记录
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_code | VARCHAR | 基金代码 |
| report_date | DATE | 报告日期 |
| holding_type | VARCHAR | 类型(stock/bond) |
| security_code | VARCHAR | 证券代码 |
| security_name | VARCHAR | 证券名称 |
| nav_ratio | DOUBLE | 占净值比例 |

## 常见问题

### Q: 如何只同步特定的基金？
A: 使用`enable`命令启用需要的基金，然后执行`sync-nav`只会同步已启用的基金。

### Q: 更新基金列表会删除我的设置吗？
A: 不会。`update-list`只添加新基金，不会修改已有基金的`is_enabled`状态。

### Q: 如何查看任务执行历史？
A: 使用`python main.py logs`查看任务日志，包括手动触发和定时任务执行记录。

### Q: 定时任务没有执行怎么办？
A: 检查：
1. `python main.py schedule`是否在运行
2. 是否有已启用的基金
3. 查看日志文件 `logs/lof_data.log`

### Q: 如何备份数据？
A: 直接复制 `lof_funds.db` 文件即可。

## Python API使用

```python
from database import DatabaseManager
from data_processor import DataProcessor

# 数据库操作
db = DatabaseManager()

# 获取已启用的基金
enabled = db.get_enabled_funds()
print(enabled)

# 启用基金
db.enable_fund('159972')

# 查询净值
nav = db.query_nav('159972', days=30)
print(nav)

# 查询持仓
holdings = db.query_holdings('159972')
print(holdings)

# 获取统计
stats = db.get_stats()
print(stats)

# 获取日志
logs = db.get_task_logs(limit=10)
print(logs)

db.close()

# 数据同步
processor = DataProcessor()

# 同步净值（手动触发）
processor.sync_nav_for_enabled_funds(triggered_by='manual')

# 同步持仓
processor.sync_holdings_for_enabled_funds(triggered_by='manual')

# 更新基金列表
processor.update_fund_list(triggered_by='manual')

processor.db.close()
```
