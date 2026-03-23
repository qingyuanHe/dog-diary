# 狗狗日记 AI 项目

一个使用 Claude AI 从狗狗视角生成日记的 Web 应用。

## 功能特点

- 📸 上传狗狗的照片（支持多张）
- 🤖 使用 Claude Opus 4.6 AI 分析图片
- 📝 从狗狗的视角生成温馨的日记
- 🎨 美观的 Web 界面
- 📚 历史日记管理

## 技术栈

- **后端**: Flask (Python)
- **AI**: Claude API (Anthropic)
- **前端**: Bootstrap 5 + JavaScript
- **存储**: 本地文件系统 + JSON

## 安装步骤

### 1. 克隆项目

```bash
cd 狗狗日记
```

### 2. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的 API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
ANTHROPIC_API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here
```

获取 Anthropic API Key：访问 https://console.anthropic.com/

### 5. 运行应用

```bash
python app.py
```

访问 http://localhost:5000

## 使用说明

1. **上传照片**: 在首页选择日期并上传 1-10 张狗狗的照片
2. **生成日记**: 点击"生成日记"按钮，AI 将分析照片并生成日记（需要 20-30 秒）
3. **查看日记**: 生成完成后自动跳转到日记详情页
4. **历史记录**: 点击"历史记录"查看所有日记

## 项目结构

```
狗狗日记/
├── app.py                 # Flask 主应用
├── config.py             # 配置文件
├── requirements.txt      # Python 依赖
├── .env                  # 环境变量（需自行创建）
├── .env.example          # 环境变量模板
├── src/
│   ├── __init__.py
│   ├── analyzer.py       # Claude API 图片分析
│   ├── diary_generator.py # 日记生成逻辑
│   └── storage.py        # 数据存储管理
├── static/
│   ├── css/
│   │   └── style.css     # 样式文件
│   ├── js/
│   │   └── main.js       # 前端 JavaScript
│   └── uploads/          # 上传的图片
├── templates/
│   ├── index.html        # 主页
│   ├── diary.html        # 日记详情页
│   ├── history.html      # 历史记录页
│   └── error.html        # 错误页面
└── data/
    ├── diaries/          # 日记 JSON 文件
    └── raw/              # 原始文件备份
```

## API 成本说明

- 使用 Claude Opus 4.6 模型
- 图片分析成本较高（约 $0.005-0.01 每张图片）
- 建议初期控制测试频率

## 注意事项

1. **API 密钥安全**: 不要将 `.env` 文件提交到 git
2. **文件大小**: 单个文件最大 16MB
3. **支持格式**: JPG, PNG, GIF
4. **隐私保护**: 照片仅存储在本地，不会上传到第三方

## 开发计划

- [ ] 支持视频分析
- [ ] 添加用户系统
- [ ] 支持多只宠物
- [ ] 情绪趋势分析
- [ ] 移动端 App
- [ ] 自动定��采集

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提 Issue。
