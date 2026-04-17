# LOF基金数据API接口文档 v2.0

## 概述

本文档描述了LOF基金数据API的所有接口。本API基于FastAPI构建，支持按需同步、任务管理和日志查询。

**基础信息：**
- **API Base URL**: `http://localhost:8000`
- **API版本**: v2.0.0
- **数据格式**: JSON
- **字符编码**: UTF-8
- **交互式文档**: `http://localhost:8000/docs`
- **数据库**: DuckDB（使用连接池优化性能）

**性能优化：**
- **轻量级连接池**: 懒加载模式，按需创建连接，不预占用内存
- **空闲回收**: 空闲2分钟后自动关闭连接，节约内存资源
- **线程安全**: 连接池支持多线程并发访问
- **健康检查**: 自动检测并替换失效连接
- **资源配置**: 最大3个连接（DuckDB嵌入式数据库无需太多并发）

## 快速开始

### 1. 安装依赖

```bash
pip install fastapi uvicorn
```

### 2. 启动API服务

```bash
python api_server.py
```

### 3. 测试API

```bash
curl http://localhost:8000/health
```

---

## API接口列表

### 基础接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | API信息 |
| GET | `/health` | 健康检查 |
| GET | `/api/v1/pool-status` | 连接池状态 |

### 基金管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/funds` | 获取基金列表 |
| POST | `/api/v1/funds/enable` | 启用基金同步 |
| POST | `/api/v1/funds/disable` | 禁用基金同步 |

### 数据查询

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/nav/{fund_code}` | 获取净值数据 |
| GET | `/api/v1/holdings/{fund_code}` | 获取持仓数据 |
| GET | `/api/v1/stats` | 获取统计信息 |
| GET | `/api/v1/logs` | 获取任务日志 |

### 数据同步（手动触发）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/sync/nav` | 同步净值数据 |
| POST | `/api/v1/sync/holdings` | 同步持仓数据 |
| POST | `/api/v1/sync/update-list` | 更新基金列表 |

---

## 接口详情

### 获取基金列表

**GET** `/api/v1/funds`

**参数:**
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| keyword | string | 否 | - | 搜索关键词 |
| enabled_only | boolean | 否 | false | 只显示已启用的基金 |
| limit | integer | 否 | 50 | 返回数量限制(1-1000) |

**响应示例:**
```json
{
  "code": 200,
  "data": [
    {
      "fund_code": "159972",
      "fund_name": "5年地方债ETF鹏华",
      "fund_type": "指数型-固收",
      "is_enabled": true
    }
  ],
  "total": 1
}
```

### 启用基金同步

**POST** `/api/v1/funds/enable`

**请求体:**
```json
["159972", "159816"]
```

**响应示例:**
```json
{
  "code": 200,
  "message": "成功启用 2 只基金",
  "enabled_count": 2
}
```

### 禁用基金同步

**POST** `/api/v1/funds/disable`

**请求体:**
```json
["159972"]
```

### 获取净值数据

**GET** `/api/v1/nav/{fund_code}`

**参数:**
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| fund_code | string | 是 | - | 基金代码（路径参数） |
| days | integer | 否 | 30 | 查询天数(1-3650) |

**响应示例:**
```json
{
  "code": 200,
  "data": [
    {
      "nav_date": "2026-04-15",
      "unit_nav": 1.2345,
      "accumulated_nav": 1.5678,
      "daily_growth_rate": 0.25,
      "purchase_status": "开放申购",
      "redemption_status": "开放赎回"
    }
  ],
  "fund_code": "159972",
  "total": 30
}
```

### 获取持仓数据

**GET** `/api/v1/holdings/{fund_code}`

**参数:**
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| fund_code | string | 是 | - | 基金代码 |
| report_date | string | 否 | - | 报告日期(YYYY-MM-DD) |
| limit | integer | 否 | 20 | 返回数量(1-100) |

**响应示例:**
```json
{
  "code": 200,
  "data": [
    {
      "holding_type": "stock",
      "security_code": "600519",
      "security_name": "贵州茅台",
      "holding_shares": 10000,
      "holding_market_value": 17000000,
      "nav_ratio": 8.5,
      "industry": "白酒"
    }
  ],
  "fund_code": "159972",
  "total": 10
}
```

### 获取统计信息

**GET** `/api/v1/stats`

**响应示例:**
```json
{
  "code": 200,
  "data": {
    "total_funds": 1457,
    "enabled_funds": 5,
    "nav_records": 1250,
    "trading_records": 0,
    "holding_records": 150
  }
}
```

### 获取任务日志

**GET** `/api/v1/logs`

**参数:**
| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| limit | integer | 否 | 20 | 日志数量(1-100) |

**响应示例:**
```json
{
  "code": 200,
  "data": [
    {
      "id": 5,
      "task_name": "净值数据同步",
      "task_type": "sync_nav",
      "status": "completed",
      "message": "成功处理2只基金",
      "records_processed": 486,
      "started_at": "2026-04-15 22:27:06",
      "completed_at": "2026-04-15 22:27:11",
      "duration_seconds": 4.5,
      "triggered_by": "manual"
    }
  ],
  "total": 1
}
```

### 同步净值数据

**POST** `/api/v1/sync/nav`

手动触发净值数据同步，只同步已启用的基金。

**响应示例:**
```json
{
  "code": 200,
  "message": "净值数据同步完成",
  "records_inserted": 486
}
```

### 同步持仓数据

**POST** `/api/v1/sync/holdings`

手动触发持仓数据同步。

### 更新基金列表

**POST** `/api/v1/sync/update-list`

手动触发基金列表更新，添加新基金。

### 连接池状态

**GET** `/api/v1/pool-status`

获取数据库连接池的当前状态，用于监控和调试。

**响应示例:**
```json
{
  "code": 200,
  "data": {
    "max_connections": 3,
    "active_connections": 0,
    "idle_connections": 0,
    "idle_timeout_seconds": 120,
    "database_path": "lof_funds.db"
  }
}
```

**字段说明:**
- `max_connections`: 连接池最大连接数（默认3）
- `active_connections`: 当前正在使用的连接数
- `idle_connections`: 空闲等待复用的连接数
- `idle_timeout_seconds`: 空闲超时时间（秒），超时后自动关闭
- `database_path`: 数据库文件路径

**注意**: 
- 采用懒加载策略，启动时不会预创建连接
- 空闲连接会在 `idle_timeout_seconds` 后自动关闭，节约内存
- `active_connections + idle_connections <= max_connections`

---

## 前端集成示例

### JavaScript/TypeScript

```javascript
const API_BASE = 'http://localhost:8000';

// 获取基金列表
async function getFunds(keyword = '', enabledOnly = false) {
  const params = new URLSearchParams({
    keyword,
    enabled_only: enabledOnly,
    limit: 50
  });
  const res = await fetch(`${API_BASE}/api/v1/funds?${params}`);
  return res.json();
}

// 启用基金
async function enableFunds(codes) {
  const res = await fetch(`${API_BASE}/api/v1/funds/enable`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(codes)
  });
  return res.json();
}

// 获取净值
async function getNav(fundCode, days = 30) {
  const res = await fetch(`${API_BASE}/api/v1/nav/${fundCode}?days=${days}`);
  return res.json();
}

// 触发同步
async function syncNav() {
  const res = await fetch(`${API_BASE}/api/v1/sync/nav`, { method: 'POST' });
  return res.json();
}
```

### Python

```python
import requests

API_BASE = "http://localhost:8000"

def get_funds(enabled_only=False):
    return requests.get(f"{API_BASE}/api/v1/funds", 
                       params={"enabled_only": enabled_only}).json()

def enable_funds(codes):
    return requests.post(f"{API_BASE}/api/v1/funds/enable", json=codes).json()

def get_nav(fund_code, days=30):
    return requests.get(f"{API_BASE}/api/v1/nav/{fund_code}",
                       params={"days": days}).json()

def sync_nav():
    return requests.post(f"{API_BASE}/api/v1/sync/nav").json()
```

---

## 错误处理

所有错误返回HTTP状态码和错误信息：

```json
{
  "detail": "错误描述"
}
```

**常见状态码:**
| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

---

## 注意事项

1. **CORS**: 默认允许所有来源，生产环境应限制具体域名
2. **认证**: 当前无认证机制，内网使用；外网需添加认证
3. **限流**: 建议前端实现防抖，避免频繁调用同步接口
4. **数据库连接池**: 
   - 轻量级设计，懒加载模式（不预创建连接）
   - 默认最大3个连接，按需创建
   - 空闲2分钟后自动关闭，节约内存
   - 连接自动复用，减少创建开销
   - 高并发时如果连接池耗尽，请求会等待可用连接（超时5秒）
   - 可通过 `/api/v1/pool-status` 监控连接池状态
5. **性能优化**: 
   - 启动时不占用额外内存，使用时才创建连接
   - 空闲连接自动回收，长期不用时几乎零内存占用
   - 支持多线程并发访问
   - 自动健康检查，失效连接会被替换
