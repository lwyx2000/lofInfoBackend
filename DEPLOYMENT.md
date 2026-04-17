# LOF基金API部署指南

## 本地开发环境部署

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 初始化数据库

```bash
python main.py init
```

### 3. 同步数据（可选但推荐）

```bash
# 全量同步
python main.py sync

# 或仅同步部分数据用于测试
python main.py sync-nav
```

### 4. 启动API服务

**Windows:**
```bash
start_api.bat
```

**Linux/Mac:**
```bash
chmod +x start_api.sh
./start_api.sh
```

**或直接运行:**
```bash
python api_server.py
```

服务将在 `http://localhost:8000` 启动

---

## 生产环境部署

### 方案一：使用Gunicorn + Uvicorn（推荐）

#### 1. 安装Gunicorn

```bash
pip install gunicorn
```

#### 2. 创建启动脚本 `start_production.sh`

```bash
#!/bin/bash

# 设置工作目录
cd /path/to/lofInfo

# 启动Gunicorn
gunicorn api_server:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log \
    --daemon
```

#### 3. 赋予执行权限并启动

```bash
chmod +x start_production.sh
./start_production.sh
```

### 方案二：使用Systemd服务（Linux）

#### 1. 创建服务文件 `/etc/systemd/system/lof-api.service`

```ini
[Unit]
Description=LOF Fund Data API Service
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/lofInfo
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn api_server:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile /var/log/lof-api/access.log \
    --error-logfile /var/log/lof-api/error.log
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

#### 2. 启动服务

```bash
sudo systemctl daemon-reload
sudo systemctl start lof-api
sudo systemctl enable lof-api  # 开机自启
```

#### 3. 查看状态

```bash
sudo systemctl status lof-api
```

### 方案三：使用Docker容器化部署

#### 1. 创建 `Dockerfile`

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建日志目录
RUN mkdir -p logs

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. 创建 `docker-compose.yml`

```yaml
version: '3.8'

services:
  lof-api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./lof_funds.db:/app/lof_funds.db
      - ./logs:/app/logs
    environment:
      - DB_PATH=/app/lof_funds.db
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

#### 3. 构建并运行

```bash
docker-compose up -d
```

---

## 使用Nginx反向代理

### 1. 安装Nginx

```bash
# Ubuntu/Debian
sudo apt-get install nginx

# CentOS/RHEL
sudo yum install nginx
```

### 2. 配置Nginx

创建配置文件 `/etc/nginx/sites-available/lof-api`:

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    # 日志
    access_log /var/log/nginx/lof-api-access.log;
    error_log /var/log/nginx/lof-api-error.log;

    # 请求大小限制
    client_max_body_size 10M;

    # 超时设置
    proxy_connect_timeout 60s;
    proxy_send_timeout 60s;
    proxy_read_timeout 60s;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket支持（如果需要）
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # 静态文件缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

### 3. 启用配置

```bash
sudo ln -s /etc/nginx/sites-available/lof-api /etc/nginx/sites-enabled/
sudo nginx -t  # 测试配置
sudo systemctl restart nginx
```

### 4. 配置HTTPS（使用Let's Encrypt）

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com
```

---

## 安全加固

### 1. 修改CORS配置

编辑 `api_server.py`，限制允许的域名：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ],
    allow_credentials=True,
    allow_methods=["GET"],  # 只允许GET请求
    allow_headers=["*"],
)
```

### 2. 添加API认证

#### 简单Token认证示例：

```python
from fastapi import Header, HTTPException

API_TOKEN = "your-secret-token"

@app.get("/api/v1/funds")
async def get_funds(x_api_token: str = Header(None)):
    if x_api_token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    # ... 原有逻辑
```

#### 或使用JWT：

```bash
pip install PyJWT
```

```python
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key"

def create_token(user_id: str):
    expire = datetime.utcnow() + timedelta(days=30)
    payload = {"user_id": user_id, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

### 3. 添加速率限制

```bash
pip install slowapi
```

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/v1/funds")
@limiter.limit("100/minute")  # 每分钟100次请求
async def get_funds(request: Request):
    # ... 原有逻辑
```

### 4. 数据库备份

创建定时备份脚本 `backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_FILE="/path/to/lofInfo/lof_funds.db"

# 创建备份目录
mkdir -p $BACKUP_DIR

# 复制数据库文件
cp $DB_FILE "$BACKUP_DIR/lof_funds_$DATE.db"

# 压缩备份
gzip "$BACKUP_DIR/lof_funds_$DATE.db"

# 删除7天前的备份
find $BACKUP_DIR -name "lof_funds_*.db.gz" -mtime +7 -delete

echo "Backup completed: lof_funds_$DATE.db.gz"
```

添加到crontab：

```bash
# 每天凌晨2点备份
0 2 * * * /path/to/backup.sh
```

---

## 监控和日志

### 1. 查看实时日志

```bash
# Gunicorn日志
tail -f logs/access.log
tail -f logs/error.log

# Systemd日志
journalctl -u lof-api -f
```

### 2. 添加健康检查监控

```bash
# 添加到crontab，每5分钟检查一次
*/5 * * * * curl -f http://localhost:8000/health || echo "API is down!" | mail -s "API Alert" admin@example.com
```

### 3. 使用Prometheus监控（可选）

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

访问 `http://localhost:8000/metrics` 查看指标。

---

## 性能优化

### 1. 数据库优化

```python
# 在 database.py 中添加索引
self.conn.execute("""
    CREATE INDEX IF NOT EXISTS idx_nav_fund_date 
    ON nav_records(fund_code, nav_date DESC)
""")

self.conn.execute("""
    CREATE INDEX IF NOT EXISTS idx_trading_fund_date 
    ON trading_records(fund_code, trade_date DESC)
""")
```

### 2. 启用响应缓存

```bash
pip install fastapi-cache2 redis
```

```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url("redis://localhost")
    FastAPICache.init(RedisBackend(redis), prefix="lof-api:")

@app.get("/api/v1/funds/{fund_code}")
@cache(expire=300)  # 缓存5分钟
async def get_fund_detail(fund_code: str):
    # ... 原有逻辑
```

### 3. 调整Worker数量

```bash
# 根据CPU核心数调整
gunicorn api_server:app --workers $(nproc * 2 + 1) ...
```

---

## 故障排查

### 常见问题

#### 1. 端口被占用

```bash
# 查找占用端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>
```

#### 2. 内存不足

```bash
# 查看内存使用
htop

# 减少worker数量
--workers 2
```

#### 3. 数据库锁定

```python
# 确保正确关闭连接
db.close()
```

#### 4. CORS错误

检查浏览器控制台的错误信息，确认CORS配置正确。

---

## 更新和维护

### 更新代码

```bash
# 拉取最新代码
git pull

# 安装新依赖
pip install -r requirements.txt

# 重启服务
sudo systemctl restart lof-api
```

### 数据库迁移

如需修改表结构，创建迁移脚本：

```python
# migration.py
from database import DatabaseManager

db = DatabaseManager()

# 添加新字段
db.conn.execute("ALTER TABLE lof_funds ADD COLUMN new_field VARCHAR")

db.close()
```

---

## 联系支持

如有问题，请查看：
- API文档: http://localhost:8000/docs
- 项目README: README.md
- API快速开始: API_QUICKSTART.md
