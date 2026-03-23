# 部署指南

本指南提供了将狗狗日记应用部署到生产环境的详细步骤。

---

## 快速部署选项

### 选项 1：Render（推荐）

**优势**：免费套餐，自动 HTTPS，简单配置

1. **准备工作**
   - 注册 [Render](https://render.com/) 账号
   - 将代码推送到 GitHub

2. **创建 Web Service**
   - 在 Render 仪表板点击 "New +" → "Web Service"
   - 连接你的 GitHub 仓库
   - 配置如下：

```yaml
Name: dog-diary
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
```

3. **配置环境变量**
   - `ANTHROPIC_API_KEY`: 你的 Claude API 密钥
   - `SECRET_KEY`: 随机生成的密钥（使用 `python -c "import secrets; print(secrets.token_hex(32))"`）
   - `DEBUG`: False

4. **部署**
   - 点击 "Create Web Service"
   - Render 会自动构建和部署

---

### 选项 2：Railway

**优势**：简单部署，良好的开发体验

1. **安装 Railway CLI**
```bash
npm install -g @railway/cli
railway login
```

2. **初始化项目**
```bash
railway init
railway link
```

3. **配置环境变量**
```bash
railway variables set ANTHROPIC_API_KEY=your_key_here
railway variables set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
railway variables set DEBUG=False
```

4. **部署**
```bash
railway up
```

---

### 选项 3：Fly.io

**优势**：全球 CDN，低延迟

1. **安装 Fly CLI**
```bash
curl -L https://fly.io/install.sh | sh
fly auth login
```

2. **初始化应用**
```bash
fly launch
```

3. **配置环境变量**
```bash
fly secrets set ANTHROPIC_API_KEY=your_key_here
fly secrets set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

4. **部署**
```bash
fly deploy
```

---

## 生产环境配置

### 1. 使用 Gunicorn

创建 `gunicorn_config.py`：

```python
# Gunicorn 配置
bind = "0.0.0.0:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# 日志
accesslog = "logs/access.log"
errorlog = "logs/error.log"
loglevel = "info"

# 进程命名
proc_name = "dog-diary"

# 安全
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190
```

启动命令：
```bash
gunicorn -c gunicorn_config.py app:app
```

---

### 2. 使用 Nginx 反向代理

创建 `/etc/nginx/sites-available/dog-diary`：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 重定向到 HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL 证书（使用 Let's Encrypt）
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # 静态文件
    location /static {
        alias /path/to/dog-diary/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # 上传文件
    location /static/uploads {
        alias /path/to/dog-diary/static/uploads;
        expires 7d;
    }

    # 应用
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置（API 调用可能需要较长时间）
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }

    # 文件上传大小限制
    client_max_body_size 16M;
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/dog-diary /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

### 3. 使用 Systemd 服务

创建 `/etc/systemd/system/dog-diary.service`：

```ini
[Unit]
Description=Dog Diary Web Application
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/dog-diary
Environment="PATH=/path/to/dog-diary/venv/bin"
ExecStart=/path/to/dog-diary/venv/bin/gunicorn -c gunicorn_config.py app:app
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
```

管理服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable dog-diary
sudo systemctl start dog-diary
sudo systemctl status dog-diary
```

---

## Docker 部署

### Dockerfile

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p logs data/diaries data/raw static/uploads

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/')"

# 启动命令
CMD ["gunicorn", "-b", "0.0.0.0:8000", "-w", "4", "--timeout", "120", "app:app"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - SECRET_KEY=${SECRET_KEY}
      - DEBUG=False
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./static/uploads:/app/static/uploads
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./static:/usr/share/nginx/html/static:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on:
      - web
    restart: unless-stopped
```

构建和运行：
```bash
docker-compose up -d
docker-compose logs -f
```

---

## 环境变量

### 必需变量

```bash
# Claude API 密钥
ANTHROPIC_API_KEY=sk-ant-api03-...

# Flask 密钥（用于会话和 CSRF）
SECRET_KEY=your-random-secret-key-here
```

### 可选变量

```bash
# 调试模式（生产环境必须为 False）
DEBUG=False

# 日志级别
LOG_LEVEL=INFO

# 文件上传限制（字节）
MAX_CONTENT_LENGTH=16777216

# 速率限制
RATELIMIT_STORAGE_URL=redis://localhost:6379

# 数据库（如果使用）
DATABASE_URL=postgresql://user:pass@localhost/dbname
```

---

## 数据持久化

### 文件存储

**当前方案**：本地文件系统
- `data/diaries/` - 日记 JSON 文件
- `data/raw/` - 原始文件备份
- `static/uploads/` - 上传的图片
- `data/api_costs.json` - API 成本数据

**生产建议**：
1. 使用对象存储（S3, MinIO, Cloudinary）
2. 定期备份到云存储
3. 使用 CDN 加速静态资源

### 数据库迁移（可选）

如果需要迁移到数据库：

1. **安装依赖**
```bash
pip install psycopg2-binary sqlalchemy alembic
```

2. **创建数据库模型**
```python
from sqlalchemy import create_engine, Column, String, Text, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Diary(Base):
    __tablename__ = 'diaries'

    date = Column(String(10), primary_key=True)
    title = Column(String(200))
    content = Column(Text)
    mood = Column(JSON)
    images = Column(JSON)
    created_at = Column(DateTime)
```

---

## 监控和日志

### 日志聚合

**推荐工具**：
- **Sentry** - 错误追踪
- **Datadog** - 应用性能监控
- **CloudWatch** - AWS 日志聚合

### 健康检查

添加健康检查端点（已在 `app.py` 中）：

```python
@app.route('/health')
def health():
    return jsonify({'status': 'healthy'}), 200
```

### 监控指标

关键指标：
- 请求速率和响应时间
- 错误率
- API 调用次数和成本
- 磁盘使用率

---

## 安全检查清单

部署前确保：

- [ ] `DEBUG=False` 在生产环境
- [ ] 使用强随机 `SECRET_KEY`
- [ ] HTTPS 已启用
- [ ] 环境变量不在代码中
- [ ] `.env` 文件在 `.gitignore` 中
- [ ] 文件上传限制已配置
- [ ] 速率限制已启用
- [ ] CSRF 保护已启用
- [ ] 安全响应头已配置
- [ ] 日志不包含敏感信息
- [ ] 定期备份数据
- [ ] 监控和告警已设置

---

## 故障排查

### 常见问题

**1. API 调用超时**
```bash
# 增加 Gunicorn 超时
gunicorn --timeout 180 app:app
```

**2. 文件上传失败**
```bash
# 检查文件权限
chmod 755 static/uploads data/diaries data/raw

# 检查磁盘空间
df -h
```

**3. 内存不足**
```bash
# 减少 Gunicorn workers
gunicorn -w 2 app:app
```

**4. 日志文件过大**
```bash
# 手动清理旧日志
find logs/ -name "*.log" -mtime +30 -delete
```

---

## 性能优化

### 1. 启用 Gzip 压缩

在 Nginx 配置中：
```nginx
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css text/xml text/javascript application/json application/javascript;
```

### 2. 静态资源缓存

```nginx
location /static {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### 3. 使用 CDN

推荐服务：
- Cloudflare
- AWS CloudFront
- Fastly

---

## 扩展部署

### 负载均衡

使用 Nginx 负载均衡多个实例：

```nginx
upstream dog_diary {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    location / {
        proxy_pass http://dog_diary;
    }
}
```

### 自动扩展

使用 Kubernetes 或云平台的自动扩展功能：
- AWS ECS/EKS
- Google Cloud Run
- Azure Container Instances

---

## 备份策略

### 自动备份脚本

创建 `backup.sh`：

```bash
#!/bin/bash

BACKUP_DIR="/backups/dog-diary"
DATE=$(date +%Y%m%d_%H%M%S)

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据
tar -czf $BACKUP_DIR/data_$DATE.tar.gz data/
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz static/uploads/

# 保留最近 30 天的备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

添加到 crontab：
```bash
# 每天凌晨 2 点备份
0 2 * * * /path/to/backup.sh
```

---

## 总结

选择合适的部署方案：

- **快速原型/个人项目** → Render/Railway（免费套餐）
- **小型生产应用** → VPS + Nginx + Gunicorn
- **企业级应用** → Docker + Kubernetes + 云服务

记住：
1. 始终使用 HTTPS
2. 定期备份数据
3. 监控应用健康
4. 保持依赖更新
5. 遵循安全最佳实践
