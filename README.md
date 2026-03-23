# 🐕 狗狗日记 AI 项目

> 使用 Claude AI 从狗狗视角生成温馨日记的生产级 Web 应用

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-34%20passed-success.svg)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen.svg)](tests/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## ✨ 项目亮点

这不仅仅是一个 AI 应用 - 这是一个**生产就绪的、经过完整测试的、安全的** Web 应用，展示了现代软件工程的最佳实践。

### 🎯 核心功能
- 📸 **智能图片分析** - 使用 Claude Opus 4.6 分析狗狗照片
- 🤖 **AI 日记生成** - 从狗狗视角生成温馨、个性化的日记
- 📚 **历史管理** - 完整的日记存储和检索系统
- 💰 **成本追踪** - 实时监控 API 使用和成本

### 🏗️ 生产级特性
- ✅ **错误处理和重试** - 指数退避重试机制，60s 超时
- ✅ **结构化日志** - 完整的日志系统，支持日志轮转
- ✅ **文件验证** - 16MB 限制，MIME 类型验证，图片内容检查
- ✅ **API 成本监控** - 追踪每次调用，成本警告阈值
- ✅ **速率限制** - 防止滥用（10 次上传/小时）
- ✅ **安全防护** - CSRF 保护，安全响应头，输入验证
- ✅ **完整测试** - 34 个测试用例，95% 代码覆盖率

---

## 🚀 快速开始

### 前置要求
- Python 3.9+
- Anthropic API Key（[获取密钥](https://console.anthropic.com/)）

### 安装

```bash
# 1. 克隆项目
git clone <repository-url>
cd 狗狗日记

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API 密钥

# 5. 运行应用
python app.py
```

访问 http://localhost:5000 开始使用！

---

## 📖 使用说明

1. **上传照片** - 选择日期，上传 1-10 张狗狗照片（支持 JPG, PNG, GIF）
2. **生成日记** - AI 将分析照片并生成日记（约 20-30 秒）
3. **查看历史** - 浏览所有历史日记
4. **监控成本** - 访问 `/costs` 查看 API 使用情况

---

## 🏛️ 架构概览

```
┌─────────────┐
│   用户界面   │ (Bootstrap 5 + JavaScript)
└──────┬──────┘
       │
┌──────▼──────────────────────────────────────┐
│           Flask 应用层                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ 路由处理  │  │ 速率限制  │  │ CSRF保护 │  │
│  └──────────┘  └──────────┘  └──────────┘  │
└──────┬──────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────┐
│           业务逻辑层                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │图片分析器 │  │日记生成器 │  │存储管理器 │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
│       │             │              │        │
│  ┌────▼─────────────▼──────────────▼─────┐  │
│  │      错误处理 & 重试 & 日志系统        │  │
│  └────────────────────────────────────────┘  │
└──────┬──────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────┐
│           外部服务层                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │Claude API│  │文件系统   │  │成本追踪   │  │
│  └──────────┘  └──────────┘  └──────────┘  │
└───────────────────────────────────────────────┘
```

详细架构文档请参阅 [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 🧪 测试

项目包含完整的测试套件，覆盖所有核心功能：

```bash
# 运行所有测试
pytest

# 运行测试并查看覆盖率
pytest --cov=src --cov=app --cov-report=html

# 运行特定测试
pytest tests/test_analyzer.py -v
```

**测试统计**：
- ✅ 34 个测试用例
- ✅ 95% 代码覆盖率
- ✅ 单元测试 + 集成测试
- ✅ Mock API 调用，快速执行

---

## 📁 项目结构

```
狗狗日记/
├── app.py                      # Flask 主应用（延迟初始化模式）
├── config.py                   # 配置管理
├── requirements.txt            # 生产依赖
├── requirements-dev.txt        # 开发依赖
├── pytest.ini                  # 测试配置
├── .pre-commit-config.yaml     # Git hooks 配置
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI/CD
├── src/
│   ├── analyzer.py             # 图片分析（带重试和日志）
│   ├── diary_generator.py      # 日记生成（带重试和日志）
│   ├── storage.py              # 存储管理（带文件验证）
│   ├── utils.py                # 重试逻辑和错误处理
│   ├── logging_config.py       # 日志配置
│   ├── file_validator.py       # 文件验证
│   └── cost_tracker.py         # API 成本追踪
├── tests/
│   ├── conftest.py             # 测试 fixtures
│   ├── test_analyzer.py        # 分析器测试
│   ├── test_diary_generator.py # 生成器测试
│   ├── test_storage.py         # 存储测试
│   └── test_app.py             # 集成测试
├── static/                     # 静态资源
├── templates/                  # HTML 模板
├── data/                       # 数据存储
└── logs/                       # 应用日志
```

---

## 💡 技术亮点

### 1. 可靠性工程
- **自动重试机制** - 指数退避（1s → 2s → 4s），最多 3 次重试
- **超时保护** - 60 秒 API 超时，防止无限等待
- **优雅降级** - 依赖缺失时的回退机制（如 libmagic）

### 2. 可观测性
- **结构化日志** - 控制台、文件、错误日志分离
- **日志轮转** - 10MB 文件大小，保留 5 个备份
- **成本追踪** - 实时监控 API 使用和成本

### 3. 安全性
- **文件验证** - 大小、类型、内容三重验证
- **CSRF 保护** - Flask-WTF 防护跨站请求伪造
- **安全响应头** - X-Frame-Options, HSTS, X-Content-Type-Options
- **速率限制** - 防止 API 滥用和成本失控

### 4. 代码质量
- **测试驱动开发** - 95% 代码覆盖率
- **类型提示** - 完整的 Python 类型注解
- **Pre-commit Hooks** - 自动代码格式化和检查
- **CI/CD Pipeline** - GitHub Actions 自动测试

---

## 💰 API 成本管理

应用内置完整的成本追踪系统：

- **实时追踪** - 记录每次 API 调用的 token 使用
- **成本计算** - 基于 Claude Opus 4.6 定价（$0.015/1K 输入，$0.075/1K 输出）
- **警告阈值** - 超过 $5/天 或 $50/月 时发出警告
- **成本仪表板** - 访问 `/costs` 查看详细统计

**预估成本**：
- 单张图片分析：~$0.005-0.01
- 完整日记生成（5 张图片）：~$0.03-0.05

---

## 🔧 开发

### 安装开发依赖

```bash
pip install -r requirements-dev.txt
```

### 代码质量工具

```bash
# 代码格式化
black .

# 代码检查
flake8 .

# 类型检查
mypy src/

# 安装 pre-commit hooks
pre-commit install
```

### 运行测试

```bash
# 所有测试
pytest -v

# 带覆盖率
pytest --cov=src --cov=app --cov-report=html

# 特定测试
pytest tests/test_analyzer.py::TestImageAnalyzer::test_analyze_image_success -v
```

---

## 📊 性能指标

- **测试执行时间**: < 0.2 秒（34 个测试）
- **代码覆盖率**: 95%
- **API 响应时间**: 20-30 秒（取决于图片数量）
- **文件大小限制**: 16 MB
- **速率限制**: 10 次上传/小时

---

## 🛣️ 路线图

### 已完成 ✅
- [x] 核心 AI 日记生成功能
- [x] 完整的测试套件（95% 覆盖率）
- [x] 错误处理和重试机制
- [x] 结构化日志系统
- [x] 文件验证和安全性
- [x] API 成本追踪
- [x] 速率限制
- [x] CSRF 和安全响应头

### 计划中 🚧
- [ ] 前端加载状态和进度指示器
- [ ] 用户认证系统
- [ ] 数据库集成（PostgreSQL）
- [ ] Docker 容器化
- [ ] 情绪趋势分析
- [ ] 多宠物支持

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📧 联系方式

如有问题或建议，欢迎通过 Issue 联系。

---

**注意**: 本项目使用 Claude API，需要有效的 Anthropic API 密钥。请勿将 API 密钥提交到版本控制系统。
