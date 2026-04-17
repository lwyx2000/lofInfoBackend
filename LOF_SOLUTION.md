# LOF 基金列表问题 - 已解决 ✅

## 问题描述

之前基金列表中显示的都是 ETF 基金，没有真正的 LOF 基金。

## 根本原因

**akshare 数据源限制**：
- `fund_etf_fund_daily_em()` 只返回 **ETF 基金**（1464只），不包含任何 LOF 基金
- akshare **没有提供批量获取 LOF 基金列表的接口**
- LOF 相关函数只能查询单个基金：`fund_lof_hist_em()`, `fund_lof_spot_em()`

## 解决方案 ✅

### 已实施：手动维护 LOF 基金列表

创建了 [`import_known_lof.py`](import_known_lof.py) 脚本，导入 **24 只知名的 LOF 基金**到数据库：

**包含的 LOF 基金：**
- 招商中证白酒 (161725)
- 兴全合润混合 (163406)  
- 中欧新趋势混合 (166009)
- 华宝油气 (162411)
- 红利基金 (501029)
- ...等共 24 只

### 使用方法

**1. 查看所有 LOF 基金：**
```bash
python main.py list
```

**2. 启用需要的 LOF 基金：**
```bash
python main.py enable --codes 161725 163406 166009
```

**3. 查看已启用的基金：**
```bash
python main.py list --enabled
```

**4. 同步净值数据：**
```bash
python main.py sync-nav
```

## 如何添加更多 LOF 基金

编辑 [`import_known_lof.py`](import_known_lof.py) 中的 `KNOWN_LOF_FUNDS` 列表：

```python
KNOWN_LOF_FUNDS = [
    # 添加新的 LOF 基金
    ("基金代码", "基金名称", "基金类型"),
    # 例如：
    ("161234", "某LOF基金", "LOF-混合型"),
]
```

然后重新运行：
```bash
python import_known_lof.py
```

## 当前状态

✅ **数据库中已有 24 只真正的 LOF 基金**  
✅ **已启用 5 只热门 LOF 基金用于测试**  
✅ **可以正常同步 LOF 基金的净值和持仓数据**

## 相关文件

- [`import_known_lof.py`](import_known_lof.py) - LOF 基金导入脚本
- [`data_fetcher.py`](data_fetcher.py) - 数据获取模块（已更新注释说明）
- [`database.py`](database.py) - 数据库管理
- [`main.py`](main.py) - CLI 工具

## 注意事项

⚠️ **akshare 限制**：目前无法自动获取所有 LOF 基金列表，需要手动维护  
💡 **建议**：发现新的 LOF 基金时，添加到 `KNOWN_LOF_FUNDS` 列表中
