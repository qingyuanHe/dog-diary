# 快速开始指南

## 1. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux

# 安装依赖
pip install -r requirements.txt
```

## 2. 配置 API 密钥

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入你的 Anthropic API Key
# 获取地址: https://console.anthropic.com/
```

## 3. 运行应用

```bash
python app.py
```

访问 http://localhost:5000

## 4. 使用流程

1. 在首页选择日期并上传狗狗照片（1-10张）
2. 点击"生成日记"，等待 20-30 秒
3. 查看生成的日记
4. 在"历史记录"中管理所有日记

## 核心功能

- ✅ 多图片上传和预览
- ✅ Claude Opus 4.6 AI 分析
- ✅ 从狗狗视角生成中文日记
- ✅ 自动提取情绪标签
- ✅ 美观的 Web 界面
- ✅ 历史记录管理
- ✅ 完整的错误处理

## 注意事项

- API 成本：每次生成约 $0.01-0.05（取决于图片数量）
- 首次使用需要配置 ANTHROPIC_API_KEY
- 照片仅存储在本地，保护隐私
