# LOF 基金列表说明

## 问题说明

你提到"基金列表中都是ETF基金，没有LOF基金"，这是因为：

### 当前数据源限制

本项目使用的数据源 `akshare.fund_etf_fund_daily_em()` 返回的是**所有场内交易基金**，包括：

| 基金类型 | 代码前缀 | 数量占比 | 说明 |
|---------|---------|---------|------|
| **ETF** | 15xxxx, 51xxxx, 56xxxx, 58xxxx | ~90% | 交易所交易基金 |
| **LOF** | 16xxxx, 50xxxx | ~10% | 上市型开放式基金 |
| **REITs** | 508xxx | <1% | 不动产投资信托 |

### 为什么难以纯 LOF 列表？

1. **akshare 没有专门的 LOF 列表接口**
   - `fund_lof_hist_em()` - 只能查询单个 LOF 的历史行情
   - `fund_lof_spot_em()` - 只能查询单个 LOF 的实时行情
   - 没有类似 `fund_lof_list_em()` 的批量列表接口

2. **ETF 和 LOF 在同一个数据源中**
   - `fund_etf_fund_daily_em()` 混合了所有场内基金
   - 无法通过 API 参数直接筛选

## 解决方案

### 方案1: 手动筛选 LOF 基金（推荐）

LOF 基金的代码特征：
- **16xxxx**: 深交所 LOF（最常见，如 161725 招商中证白酒）
- **50xxxx**: 上交所 LOF

你可以在查询基金列表时，通过关键词筛选：

```bash
# CLI 方式
python main.py list --keyword "16"

# API 方式  
curl "http://localhost:8000/api/v1/funds?keyword=16"
```

### 方案2: 使用基金类型字段筛选

数据库中每只基金都有 `fund_type` 字段，可以查询特定类型：

```sql
-- 查询 LOF 基金
SELECT * FROM lof_funds 
WHERE fund_code LIKE '16%' OR fund_code LIKE '50%';
```

### 方案3: 启用真正的 LOF 基金示例

以下是一些知名的 LOF 基金，你可以手动启用测试：

| 基金代码 | 基金名称 | 类型 |
|---------|---------|------|
| 161725 | 招商中证白酒指数 | LOF |
| 163406 | 兴全合润混合 | LOF |
| 166009 | 中欧新趋势混合 | LOF |
| 162605 | 景顺长城鼎益混合 | LOF |
| 501029 | 红利基金 | LOF |

启用命令：
```bash
python main.py enable 161725 163406 166009
```

## 当前状态

由于网络问题（代理连接被拒绝），目前无法从 akshare 获取最新的基金列表。

### 临时解决方案

1. **检查网络连接**
   ```bash
   # 确认是否可以访问东方财富网站
   curl https://fund.eastmoney.com
   ```

2. **关闭代理（如果使用）**
   ```bash
   # Windows
   set http_proxy=
   set https_proxy=
   
   # 然后重试
   python main.py init
   ```

3. **手动添加 LOF 基金**
   
   如果自动获取失败，可以手动插入已知的 LOF 基金：
   ```sql
   INSERT INTO lof_funds (fund_code, fund_name, fund_type, is_enabled)
   VALUES 
     ('161725', '招商中证白酒指数', 'LOF', true),
     ('163406', '兴全合润混合', 'LOF', true);
   ```

## 建议

1. **修复网络连接**：确保可以访问 `fund.eastmoney.com`
2. **使用代码前缀筛选**：查询时使用 `keyword=16` 筛选 LOF 基金
3. **关注基金类型字段**：未来可以改进数据源，增加更准确的基金类型标识

## 相关代码文件

- [`data_fetcher.py`](data_fetcher.py) - 数据获取模块
- [`database.py`](database.py) - 数据库管理
- [`main.py`](main.py) - CLI 工具
