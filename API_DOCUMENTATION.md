# LOF 基金数据 API 接口文档

## 基本信息

- **Base URL**: `http://localhost:8000`
- **数据格式**: JSON
- **字符编码**: UTF-8
- **交互式文档**: `http://localhost:8000/docs`（Swagger UI）
- **ReDoc 文档**: `http://localhost:8000/redoc`

## 统一响应格式

成功响应：
```json
{
  "code": 200,
  "data": ...,
  "total": 0
}
```

错误响应：
```json
{
  "detail": "错误描述"
}
```

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 500 | 服务器内部错误 |

---

## 接口总览

| 方法 | 路径 | 说明 | 分类 |
|------|------|------|------|
| GET | `/` | API 信息 | 基础 |
| GET | `/health` | 健康检查 | 基础 |
| GET | `/api/v1/pool-status` | 连接池状态 | 基础 |
| GET | `/api/v1/funds` | 获取基金列表 | 基金管理 |
| POST | `/api/v1/funds/enable` | 启用基金同步 | 基金管理 |
| POST | `/api/v1/funds/disable` | 禁用基金同步 | 基金管理 |
| GET | `/api/v1/nav/{fund_code}` | 获取净值数据 | 数据查询 |
| GET | `/api/v1/holdings/{fund_code}` | 获取持仓数据 | 数据查询 |
| GET | `/api/v1/stats` | 获取统计信息 | 数据查询 |
| GET | `/api/v1/logs` | 获取任务日志 | 数据查询 |
| POST | `/api/v1/sync/nav` | 同步净值数据 | 数据同步 |
| POST | `/api/v1/sync/holdings` | 同步持仓数据 | 数据同步 |
| POST | `/api/v1/sync/update-list` | 更新基金列表 | 数据同步 |

---

## 接口详情

### 1. API 信息

**GET** `/`

```json
{
  "message": "LOF基金数据API服务 v2.0",
  "description": "按需同步的LOF基金数据管理系统",
  "docs": "/docs",
  "endpoints": { ... }
}
```

### 2. 健康检查

**GET** `/health`

```json
{
  "status": "healthy"
}
```

### 3. 连接池状态

**GET** `/api/v1/pool-status`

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

### 4. 获取基金列表

**GET** `/api/v1/funds`

**Query 参数:**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| keyword | string | 否 | - | 搜索关键词（匹配基金代码或名称） |
| enabled_only | boolean | 否 | false | 只显示已启用的基金 |
| limit | integer | 否 | 50 | 返回数量限制(1-1000) |

**响应:**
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

### 5. 启用基金同步

**POST** `/api/v1/funds/enable`

**请求体:** JSON 数组，基金代码列表
```json
["159972", "159816"]
```

**响应:**
```json
{
  "code": 200,
  "message": "成功启用 2 只基金",
  "enabled_count": 2
}
```

### 6. 禁用基金同步

**POST** `/api/v1/funds/disable`

**请求体:** JSON 数组，基金代码列表
```json
["159972"]
```

**响应:**
```json
{
  "code": 200,
  "message": "成功禁用 1 只基金",
  "disabled_count": 1
}
```

### 7. 获取净值数据

**GET** `/api/v1/nav/{fund_code}`

**路径参数:**

| 参数 | 类型 | 说明 |
|------|------|------|
| fund_code | string | 基金代码 |

**Query 参数:**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| days | integer | 否 | 30 | 查询最近多少天(1-3650) |

**响应:**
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

**字段说明:**

| 字段 | 类型 | 说明 |
|------|------|------|
| nav_date | string | 净值日期(YYYY-MM-DD) |
| unit_nav | float | 单位净值 |
| accumulated_nav | float | 累计净值 |
| daily_growth_rate | float | 日增长率(%) |
| purchase_status | string | 申购状态 |
| redemption_status | string | 赎回状态 |

### 8. 获取持仓数据

**GET** `/api/v1/holdings/{fund_code}`

**路径参数:**

| 参数 | 类型 | 说明 |
|------|------|------|
| fund_code | string | 基金代码 |

**Query 参数:**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| report_date | string | 否 | - | 报告日期(YYYY-MM-DD)，不传则取最新 |
| limit | integer | 否 | 20 | 返回数量(1-100) |

**响应:**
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

**字段说明:**

| 字段 | 类型 | 说明 |
|------|------|------|
| holding_type | string | 持仓类型: stock(股票) / bond(债券) |
| security_code | string | 证券代码 |
| security_name | string | 证券名称 |
| holding_shares | float | 持仓数量 |
| holding_market_value | float | 持仓市值 |
| nav_ratio | float | 占净值比例(%) |
| industry | string | 所属行业（仅股票有值） |

### 9. 获取统计信息

**GET** `/api/v1/stats`

**响应:**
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

### 10. 获取任务日志

**GET** `/api/v1/logs`

**Query 参数:**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| limit | integer | 否 | 20 | 返回最近的日志数量(1-100) |

**响应:**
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

**字段说明:**

| 字段 | 类型 | 说明 |
|------|------|------|
| status | string | running / completed / failed |
| triggered_by | string | system(定时任务) / manual(手动触发) |
| duration_seconds | float | 执行耗时(秒) |

### 11. 同步净值数据

**POST** `/api/v1/sync/nav`

手动触发净值数据同步，只同步已启用的基金。

**响应:**
```json
{
  "code": 200,
  "message": "净值数据同步完成",
  "records_inserted": 486
}
```

### 12. 同步持仓数据

**POST** `/api/v1/sync/holdings`

手动触发持仓数据同步，只同步已启用的基金。

**响应:**
```json
{
  "code": 200,
  "message": "持仓数据同步完成",
  "records_inserted": 150
}
```

### 13. 更新基金列表

**POST** `/api/v1/sync/update-list`

手动触发基金列表更新，只添加新基金，不删除已有数据。

**响应:**
```json
{
  "code": 200,
  "message": "基金列表更新完成",
  "new_funds_added": 3
}
```

---

## 前端集成示例

### JavaScript/TypeScript (fetch)

```javascript
const API_BASE = 'http://localhost:8000';

// 获取基金列表
async function getFunds(keyword = '', enabledOnly = false) {
  const params = new URLSearchParams({ keyword, enabled_only: enabledOnly, limit: 50 });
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

// 禁用基金
async function disableFunds(codes) {
  const res = await fetch(`${API_BASE}/api/v1/funds/disable`, {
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

// 获取持仓
async function getHoldings(fundCode, limit = 20) {
  const res = await fetch(`${API_BASE}/api/v1/holdings/${fundCode}?limit=${limit}`);
  return res.json();
}

// 获取统计
async function getStats() {
  const res = await fetch(`${API_BASE}/api/v1/stats`);
  return res.json();
}

// 获取任务日志
async function getLogs(limit = 20) {
  const res = await fetch(`${API_BASE}/api/v1/logs?limit=${limit}`);
  return res.json();
}

// 同步净值
async function syncNav() {
  const res = await fetch(`${API_BASE}/api/v1/sync/nav`, { method: 'POST' });
  return res.json();
}

// 同步持仓
async function syncHoldings() {
  const res = await fetch(`${API_BASE}/api/v1/sync/holdings`, { method: 'POST' });
  return res.json();
}

// 更新基金列表
async function updateList() {
  const res = await fetch(`${API_BASE}/api/v1/sync/update-list`, { method: 'POST' });
  return res.json();
}
```

### React Hook 示例

```jsx
function useFunds(keyword = '', enabledOnly = false) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const params = new URLSearchParams({ keyword, enabled_only: enabledOnly, limit: 50 });
    fetch(`http://localhost:8000/api/v1/funds?${params}`)
      .then(res => res.json())
      .then(result => { setData(result); setLoading(false); });
  }, [keyword, enabledOnly]);

  return { data, loading };
}
```

### Vue Composition API 示例

```vue
<script setup>
import { ref, onMounted } from 'vue';

const funds = ref([]);
const loading = ref(true);

onMounted(async () => {
  const res = await fetch('http://localhost:8000/api/v1/funds?enabled_only=true&limit=50');
  const result = await res.json();
  funds.value = result.data;
  loading.value = false;
});
</script>
```

---

## 注意事项

1. **CORS**: 默认允许所有来源，生产环境应限制具体域名
2. **认证**: 当前无认证机制，内网使用；外网部署需添加认证
3. **限流**: 建议前端对同步接口做防抖处理，避免频繁调用
4. **数据同步**: 同步接口（`/sync/*`）执行时间较长，建议异步处理或显示加载状态
5. **缓存建议**: 基金列表和统计信息可前端缓存 5 分钟，减少请求频率
