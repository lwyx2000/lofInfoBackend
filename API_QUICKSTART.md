# LOF基金API快速开始指南

## 5分钟快速启动API服务

### 第一步：安装依赖

```bash
pip install fastapi uvicorn pydantic requests
```

或者安装所有依赖：

```bash
pip install -r requirements.txt
```

### 第二步：确保数据库已初始化

如果还没有数据库文件，先初始化：

```bash
python main.py init
```

建议同步一些数据（可选，但推荐）：

```bash
# 全量同步（可能需要较长时间）
python main.py sync

# 或仅同步基金列表和净值（快速）
python main.py sync-nav
```

### 第三步：启动API服务

**Windows用户：**
```bash
start_api.bat
```

**Linux/Mac用户：**
```bash
chmod +x start_api.sh
./start_api.sh
```

**或直接运行：**
```bash
python api_server.py
```

### 第四步：访问API文档

服务启动后，打开浏览器访问：

- **交互式文档（Swagger UI）**: http://localhost:8000/docs
- **ReDoc文档**: http://localhost:8000/redoc

在Swagger UI中可以直接测试所有接口！

---

## 快速测试API

### 方法1：使用浏览器

直接在浏览器中访问：

```
http://localhost:8000/api/v1/funds?limit=5
```

### 方法2：使用curl命令

```bash
# 获取基金列表
curl http://localhost:8000/api/v1/funds?limit=5

# 获取基金详情
curl http://localhost:8000/api/v1/funds/161725

# 获取净值数据
curl http://localhost:8000/api/v1/nav/161725?days=10

# 获取统计信息
curl http://localhost:8000/api/v1/stats
```

### 方法3：使用Python脚本

```python
import requests

# 获取基金列表
response = requests.get('http://localhost:8000/api/v1/funds', params={'limit': 5})
funds = response.json()
print(funds)

# 获取净值数据
response = requests.get('http://localhost:8000/api/v1/nav/161725', params={'days': 10})
nav_data = response.json()
print(nav_data)
```

### 方法4：运行测试脚本

```bash
python test_api.py
```

这会自动测试所有API接口并显示结果。

---

## 常用接口示例

### 1. 搜索基金

```javascript
// JavaScript示例
fetch('http://localhost:8000/api/v1/funds?keyword=招商&limit=10')
  .then(response => response.json())
  .then(data => {
    console.log('找到', data.total, '只基金');
    data.data.forEach(fund => {
      console.log(fund.fund_code, fund.fund_name);
    });
  });
```

### 2. 获取基金最新净值

```javascript
fetch('http://localhost:8000/api/v1/funds/161725')
  .then(response => response.json())
  .then(data => {
    const fund = data.data;
    console.log('基金:', fund.fund_name);
    console.log('最新净值:', fund.latest_nav?.unit_nav);
    console.log('日增长率:', fund.latest_nav?.daily_growth_rate + '%');
  });
```

### 3. 获取净值历史并绘制图表

```javascript
fetch('http://localhost:8000/api/v1/nav/161725?days=90')
  .then(response => response.json())
  .then(data => {
    // 反转数组，使日期从早到晚
    const navList = data.data.reverse();
    
    const dates = navList.map(item => item.nav_date);
    const values = navList.map(item => item.unit_nav);
    
    // 使用Chart.js等库绘制图表
    // drawChart(dates, values);
  });
```

### 4. 获取持仓信息

```javascript
fetch('http://localhost:8000/api/v1/holdings/161725?limit=10')
  .then(response => response.json())
  .then(data => {
    console.log('报告期:', data.report_date);
    data.data.forEach(holding => {
      const type = holding.holding_type === 'stock' ? '股票' : '债券';
      console.log(`${type}: ${holding.security_name} (${holding.nav_ratio}%)`);
    });
  });
```

---

## 前端集成示例

### React Hook示例

```jsx
import { useState, useEffect } from 'react';

function useFundData(fundCode) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await fetch(
          `http://localhost:8000/api/v1/funds/${fundCode}`
        );
        const result = await response.json();
        
        if (result.code === 200) {
          setData(result.data);
        } else {
          setError(result.message);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    if (fundCode) {
      fetchData();
    }
  }, [fundCode]);

  return { data, loading, error };
}

// 使用示例
function FundCard({ fundCode }) {
  const { data, loading, error } = useFundData(fundCode);

  if (loading) return <div>加载中...</div>;
  if (error) return <div>错误: {error}</div>;
  if (!data) return null;

  return (
    <div>
      <h3>{data.fund_name}</h3>
      <p>净值: {data.latest_nav?.unit_nav}</p>
      <p>涨跌幅: {data.latest_nav?.daily_growth_rate}%</p>
    </div>
  );
}
```

### Vue Composition API示例

```vue
<script setup>
import { ref, onMounted } from 'vue';

const props = defineProps(['fundCode']);
const fundData = ref(null);
const loading = ref(true);
const error = ref(null);

onMounted(async () => {
  try {
    const response = await fetch(
      `http://localhost:8000/api/v1/funds/${props.fundCode}`
    );
    const result = await response.json();
    
    if (result.code === 200) {
      fundData.value = result.data;
    } else {
      error.value = result.message;
    }
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div v-if="loading">加载中...</div>
  <div v-else-if="error">错误: {{ error }}</div>
  <div v-else-if="fundData">
    <h3>{{ fundData.fund_name }}</h3>
    <p>净值: {{ fundData.latest_nav?.unit_nav }}</p>
  </div>
</template>
```

---

## 性能优化建议

### 1. 使用摘要接口

列表页使用轻量级的 `/summary` 接口：

```javascript
// 而不是获取完整详情
fetch(`http://localhost:8000/api/v1/funds/${code}/summary`)
```

### 2. 添加缓存

```javascript
const cache = new Map();

async function getFundData(code) {
  // 检查缓存（5分钟有效期）
  const cached = cache.get(code);
  if (cached && Date.now() - cached.timestamp < 5 * 60 * 1000) {
    return cached.data;
  }
  
  // 从API获取
  const response = await fetch(`http://localhost:8000/api/v1/funds/${code}`);
  const result = await response.json();
  
  // 存入缓存
  cache.set(code, {
    data: result.data,
    timestamp: Date.now()
  });
  
  return result.data;
}
```

### 3. 批量请求

使用 `Promise.all` 并行请求多个基金数据：

```javascript
const fundCodes = ['161725', '161726', '161727'];
const promises = fundCodes.map(code => 
  fetch(`http://localhost:8000/api/v1/funds/${code}/summary`)
    .then(res => res.json())
);

const results = await Promise.all(promises);
```

---

## 常见问题

### Q: API无法访问？

A: 检查：
1. API服务是否已启动
2. 端口8000是否被占用
3. 防火墙是否阻止

### Q: 跨域问题？

A: API已配置CORS支持所有域名。如仍有问题，检查浏览器控制台的网络请求。

### Q: 返回数据为空？

A: 可能数据库中还没有数据，先运行 `python main.py sync` 同步数据。

### Q: 如何修改端口？

A: 修改 `api_server.py` 最后一行：
```python
uvicorn.run(app, host="0.0.0.0", port=8080)  # 改为8080端口
```

---

## 下一步

- 查看完整的 [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- 访问 http://localhost:8000/docs 查看交互式文档
- 阅读项目主 [README.md](README.md) 了解更多功能
