# DuckDB 连接池配置说明

## 设计理念

DuckDB 是**嵌入式数据库**（类似 SQLite），与 MySQL/PostgreSQL 等客户端-服务器架构不同：

| 特性 | MySQL/PostgreSQL | DuckDB |
|------|------------------|--------|
| 架构 | 客户端-服务器 | 嵌入式（进程内） |
| 连接开销 | 大（网络+认证） | 小（本地文件） |
| 持久连接 | 需要 | **不需要** |
| 内存占用 | 高 | 低 |

因此，我们的连接池采用**轻量级设计**：
- ✅ **懒加载**：不预创建连接，启动时零内存占用
- ✅ **按需创建**：有请求时才创建连接
- ✅ **空闲回收**：长时间不用自动关闭，节约内存
- ✅ **适度并发**：最大3个连接足够应付一般场景

## 当前配置

```python
# api_server.py
pool = init_db_pool(
    max_connections=3,      # 最大3个并发连接
    idle_timeout=120        # 空闲2分钟自动关闭
)
```

### 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `max_connections` | 3 | 最大并发连接数 |
| `idle_timeout` | 120秒 | 空闲超时时间（秒） |

## 如何调整配置

### 场景1: 低频访问（个人使用）
```python
pool = init_db_pool(
    max_connections=2,      # 减少最大连接
    idle_timeout=60         # 更快回收（1分钟）
)
```
**优点**: 最省内存  
**适用**: 单人使用，偶尔查询

---

### 场景2: 中频访问（小团队）
```python
pool = init_db_pool(
    max_connections=3,      # 保持默认
    idle_timeout=120        # 保持默认
)
```
**优点**: 平衡性能和内存  
**适用**: 3-5人同时使用

---

### 场景3: 高频访问（API服务）
```python
pool = init_db_pool(
    max_connections=5,      # 增加最大连接
    idle_timeout=300        # 延长回收时间（5分钟）
)
```
**优点**: 更高并发能力  
**适用**: 多用户频繁查询

---

### 场景4: 极致省内存
```python
pool = init_db_pool(
    max_connections=1,      # 只允许1个连接
    idle_timeout=30         # 30秒快速回收
)
```
**优点**: 内存占用最小  
**缺点**: 不支持并发  
**适用**: 内存受限环境

## 监控连接池状态

```bash
curl http://localhost:8000/api/v1/pool-status
```

返回示例：
```json
{
  "code": 200,
  "data": {
    "max_connections": 3,
    "active_connections": 1,    // 正在使用的连接
    "idle_connections": 0,      // 空闲等待的连接
    "idle_timeout_seconds": 120,
    "database_path": "lof_funds.db"
  }
}
```

### 状态解读

| active | idle | 含义 |
|--------|------|------|
| 0 | 0 | 无请求，零内存占用 ✅ |
| 1 | 0 | 有1个请求在处理 |
| 0 | 2 | 刚处理完请求，等待回收 |
| 3 | 0 | 达到上限，新请求需等待 ⚠️ |

## 内存占用估算

DuckDB 单个连接内存占用约 **10-50MB**（取决于查询复杂度）

| 配置 | 峰值内存 | 空闲内存 |
|------|----------|----------|
| max=3, timeout=120s | ~150MB | 0MB（全部回收后） |
| max=5, timeout=300s | ~250MB | ~100MB（有空闲连接时） |
| max=1, timeout=30s | ~50MB | 0MB |

## 常见问题

### Q1: 为什么不预创建连接？
A: DuckDB 是嵌入式数据库，连接创建非常快（毫秒级）。预创建会浪费内存，不符合"不用时不占资源"的原则。

### Q2: 空闲连接多久会被清理？
A: 后台线程每60秒检查一次，清理超过 `idle_timeout` 的空闲连接。

### Q3: 如果所有连接都在使用中怎么办？
A: 新请求会等待最多5秒，如果有连接释放则复用；如果超时则返回错误。

### Q4: 如何验证连接池是否正常工作？
A: 
```bash
# 查看初始状态（应为0连接）
curl http://localhost:8000/api/v1/pool-status

# 发起几个请求
curl http://localhost:8000/api/v1/stats
curl http://localhost:8000/api/v1/funds?limit=10

# 再次查看状态（应有活跃连接）
curl http://localhost:8000/api/v1/pool-status

# 等待2分钟后查看（空闲连接应被清理）
curl http://localhost:8000/api/v1/pool-status
```

## 总结

**核心原则**：用时创建，闲时释放，节约内存

- 🚀 **启动快**：不预创建连接，秒级启动
- 💾 **省内存**：空闲时自动清理，几乎零占用
- ⚡ **高性能**：复用空闲连接，减少创建开销
- 🔒 **线程安全**：支持并发访问，自动管理
