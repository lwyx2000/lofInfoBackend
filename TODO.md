# TODO - 后端API待开发接口

## 概述

前端已开发完成，但后端API服务尚未实现。本文档记录需要开发的后端接口。

---

## 一、文档中定义但未实现的接口

以下接口在 `doc/API_DOCUMENTATION.md` 中定义，需要实现：

### 基础接口

| 方法 | 路径 | 说明 | 状态 |
|------|------|------|------|
| GET | `/` | API信息 | ❌ 待实现 |
| GET | `/health` | 健康检查 | ❌ 待实现 |

### 基金管理

| 方法 | 路径 | 说明 | 状态 |
|------|------|------|------|
| GET | `/api/v1/funds` | 获取基金列表 | ❌ 待实现 |
| POST | `/api/v1/funds/enable` | 启用基金同步 | ❌ 待实现 |
| POST | `/api/v1/funds/disable` | 禁用基金同步 | ❌ 待实现 |

### 数据查询

| 方法 | 路径 | 说明 | 状态 |
|------|------|------|------|
| GET | `/api/v1/nav/{fund_code}` | 获取净值数据 | ❌ 待实现 |
| GET | `/api/v1/holdings/{fund_code}` | 获取持仓数据 | ❌ 待实现 |
| GET | `/api/v1/stats` | 获取统计信息 | ❌ 待实现 |
| GET | `/api/v1/logs` | 获取任务日志 | ❌ 待实现 |

### 数据同步

| 方法 | 路径 | 说明 | 状态 |
|------|------|------|------|
| POST | `/api/v1/sync/nav` | 同步净值数据 | ❌ 待实现 |
| POST | `/api/v1/sync/holdings` | 同步持仓数据 | ❌ 待实现 |
| POST | `/api/v1/sync/update-list` | 更新基金列表 | ❌ 待实现 |

---

## 二、前端需要但文档中未定义的接口

以下接口前端已调用，但API文档中未定义，需要补充：

### 1. 获取基金详情

**GET** `/api/v1/funds/{fund_code}`

**说明:** 获取单只基金的详细信息

**响应示例:**
```json
{
  "code": 200,
  "data": {
    "fund_code": "159972",
    "fund_name": "5年地方债ETF鹏华",
    "fund_type": "指数型-固收",
    "status": "正常",
    "is_enabled": true,
    "latest_nav": {
      "nav_date": "2026-04-15",
      "unit_nav": 1.2345,
      "accumulated_nav": 1.5678,
      "daily_growth_rate": 0.25,
      "purchase_status": "开放申购",
      "redemption_status": "开放赎回"
    },
    "latest_trading": {
      "trade_date": "2026-04-15",
      "open_price": 1.2300,
      "close_price": 1.2350,
      "high_price": 1.2400,
      "low_price": 1.2250,
      "volume": 100000,
      "amount": 123500,
      "change_percent": 0.25,
      "change_amount": 0.0031,
      "amplitude": 1.22,
      "turnover_rate": 0.5
    }
  }
}
```

**状态:** ❌ 待实现

---

### 2. 获取基金摘要

**GET** `/api/v1/funds/{fund_code}/summary`

**说明:** 获取基金的摘要信息（用于卡片展示）

**响应示例:**
```json
{
  "code": 200,
  "data": {
    "fund_code": "159972",
    "fund_name": "5年地方债ETF鹏华",
    "fund_type": "指数型-固收",
    "status": "正常",
    "is_enabled": true,
    "latest_nav": {
      "nav_date": "2026-04-15",
      "unit_nav": 1.2345,
      "accumulated_nav": 1.5678,
      "daily_growth_rate": 0.25,
      "purchase_status": "开放申购",
      "redemption_status": "开放赎回"
    },
    "latest_trading": {
      "trade_date": "2026-04-15",
      "close_price": 1.2350,
      "change_percent": 0.25
    }
  }
}
```

**状态:** ❌ 待实现

---

### 3. 获取交易数据

**GET** `/api/v1/trading/{fund_code}`

**说明:** 获取基金的二级市场交易数据（K线数据）

**参数:**
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| fund_code | string | 是 | - | 基金代码（路径参数） |
| days | integer | 否 | 30 | 查询天数 |
| start_date | string | 否 | - | 开始日期(YYYY-MM-DD) |
| end_date | string | 否 | - | 结束日期(YYYY-MM-DD) |

**响应示例:**
```json
{
  "code": 200,
  "data": [
    {
      "trade_date": "2026-04-15",
      "open_price": 1.2300,
      "close_price": 1.2350,
      "high_price": 1.2400,
      "low_price": 1.2250,
      "volume": 100000,
      "amount": 123500,
      "change_percent": 0.25,
      "change_amount": 0.0031,
      "amplitude": 1.22,
      "turnover_rate": 0.5
    }
  ],
  "fund_code": "159972",
  "total": 30
}
```

**状态:** ❌ 待实现

---

## 三、技术要求

### 后端框架
- FastAPI (Python)
- 数据库: SQLite 或 MySQL/PostgreSQL

### 数据表设计建议

```sql
-- 基金基础信息表
CREATE TABLE funds (
    fund_code VARCHAR(10) PRIMARY KEY,
    fund_name VARCHAR(100) NOT NULL,
    fund_type VARCHAR(50),
    status VARCHAR(20) DEFAULT '正常',
    is_enabled BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 净值数据表
CREATE TABLE nav_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_code VARCHAR(10) NOT NULL,
    nav_date DATE NOT NULL,
    unit_nav DECIMAL(10,4),
    accumulated_nav DECIMAL(10,4),
    daily_growth_rate DECIMAL(10,4),
    purchase_status VARCHAR(20),
    redemption_status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(fund_code, nav_date)
);

-- 交易数据表
CREATE TABLE trading_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_code VARCHAR(10) NOT NULL,
    trade_date DATE NOT NULL,
    open_price DECIMAL(10,4),
    close_price DECIMAL(10,4),
    high_price DECIMAL(10,4),
    low_price DECIMAL(10,4),
    volume BIGINT,
    amount DECIMAL(20,2),
    change_percent DECIMAL(10,4),
    change_amount DECIMAL(10,4),
    amplitude DECIMAL(10,4),
    turnover_rate DECIMAL(10,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(fund_code, trade_date)
);

-- 持仓数据表
CREATE TABLE holdings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_code VARCHAR(10) NOT NULL,
    report_date DATE NOT NULL,
    holding_type VARCHAR(10) NOT NULL,
    security_code VARCHAR(20) NOT NULL,
    security_name VARCHAR(100),
    holding_shares BIGINT,
    holding_market_value DECIMAL(20,2),
    nav_ratio DECIMAL(10,4),
    industry VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 任务日志表
CREATE TABLE task_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name VARCHAR(100) NOT NULL,
    task_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL,
    message TEXT,
    records_processed INTEGER DEFAULT 0,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    duration_seconds DECIMAL(10,2),
    triggered_by VARCHAR(20) DEFAULT 'manual'
);
```

---

## 四、开发优先级

1. **高优先级** - 基础功能
   - [ ] GET `/health` - 健康检查
   - [ ] GET `/api/v1/stats` - 统计信息
   - [ ] GET `/api/v1/funds` - 基金列表
   - [ ] GET `/api/v1/funds/{fund_code}` - 基金详情
   - [ ] GET `/api/v1/funds/{fund_code}/summary` - 基金摘要

2. **中优先级** - 数据展示
   - [ ] GET `/api/v1/nav/{fund_code}` - 净值数据
   - [ ] GET `/api/v1/trading/{fund_code}` - 交易数据
   - [ ] GET `/api/v1/holdings/{fund_code}` - 持仓数据

3. **低优先级** - 管理功能
   - [ ] POST `/api/v1/funds/enable` - 启用基金
   - [ ] POST `/api/v1/funds/disable` - 禁用基金
   - [ ] POST `/api/v1/sync/nav` - 同步净值
   - [ ] POST `/api/v1/sync/holdings` - 同步持仓
   - [ ] POST `/api/v1/sync/update-list` - 更新基金列表
   - [ ] GET `/api/v1/logs` - 任务日志

---

## 五、前端代理配置

前端开发服务器已配置代理，位于 `lof-fund-frontend/vite.config.ts`:

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

后端API服务需要运行在 `http://localhost:8000`。

---

## 六、启动命令

```bash
# 后端 (待创建 api_server.py)
cd d:/workspace/lofInfoClient
python api_server.py

# 前端
cd d:/workspace/lofInfoClient/lof-fund-frontend
npm run dev
```
