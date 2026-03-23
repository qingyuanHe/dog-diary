# 演示材料创建指南

本指南帮助你创建专业的演示材料，让作品集项目更具吸引力。

---

## 📸 截图清单

### 1. 主页（上传界面）
**位置**: http://localhost:5000/

**要点**：
- 显示日期选择器
- 显示文件上传区域
- 显示"生成日记"按钮
- 确保界面干净整洁

**建议**：
- 使用浏览器的全屏模式（F11）
- 隐藏浏览器工具栏（Cmd+Shift+F on Mac）
- 使用 1920x1080 分辨率

### 2. 上传过程
**要点**：
- 选择了几张狗狗照片
- 显示文件预览（如果有）
- 点击"生成日记"按钮的瞬间

### 3. 日记详情页
**位置**: http://localhost:5000/diary/YYYY-MM-DD

**要点**：
- 显示生成的日记标题
- 显示日记内容（从狗狗视角）
- 显示情绪标签
- 显示上传的照片

### 4. 历史记录页
**位置**: http://localhost:5000/history

**要点**：
- 显示多个日记条目
- 显示日期、标题、预览
- 显示整洁的列表布局

### 5. 成本仪表板
**位置**: http://localhost:5000/costs

**要点**：
- 显示 API 使用统计
- 显示成本数据（每日、每周、每月）
- 显示警告信息（如果有）

---

## 🎬 GIF 动画创建

### 推荐工具

**macOS**:
- [Kap](https://getkap.co/) - 免费，开源
- [Gifox](https://gifox.io/) - 付费，专业

**Windows**:
- [ScreenToGif](https://www.screentogif.com/) - 免费，开源
- [LICEcap](https://www.cockos.com/licecap/) - 免费

**跨平台**:
- [Peek](https://github.com/phw/peek) - Linux
- [OBS Studio](https://obsproject.com/) + 转换工具

### GIF 场景

#### 场景 1：完整的日记生成流程（30-45 秒）

**步骤**：
1. 打开主页
2. 选择日期
3. 上传 2-3 张狗狗照片
4. 点击"生成日记"
5. 等待加载（可以加速这部分）
6. 显示生成的日记
7. 滚动查看内容

**技巧**：
- 使用 2x 或 3x 加速
- 在关键步骤暂停 1-2 秒
- 最终 GIF 大小控制在 5MB 以内

#### 场景 2：浏览历史记录（15-20 秒）

**步骤**：
1. 点击"历史记录"
2. 滚动查看多个日记
3. 点击一个日记查看详情
4. 返回历史列表

#### 场景 3：成本监控（10-15 秒）

**步骤**：
1. 访问 /costs 页面
2. 显示成本统计
3. 滚动查看不同时间段的数据

---

## 🎥 演示视频（可选）

### 视频结构（2-3 分钟）

**1. 介绍（15 秒）**
- 项目名称和简介
- 核心功能概述

**2. 功能演示（90 秒）**
- 上传照片
- 生成日记
- 查看历史
- 成本监控

**3. 技术亮点（30 秒）**
- 快速展示代码结构
- 提及测试覆盖率
- 展示 CI/CD pipeline

**4. 总结（15 秒）**
- 项目价值
- GitHub 链接

### 录制工具

- **OBS Studio** - 免费，专业
- **Loom** - 简单，云端
- **QuickTime** (Mac) - 内置

### 视频优化

```bash
# 使用 FFmpeg 压缩视频
ffmpeg -i input.mov -vcodec h264 -acodec aac -b:v 2M output.mp4

# 转换为 GIF
ffmpeg -i input.mp4 -vf "fps=10,scale=800:-1:flags=lanczos" output.gif
```

---

## 📝 截图最佳实践

### 1. 准备工作

**清理界面**：
```bash
# 关闭不必要的浏览器标签
# 隐藏书签栏
# 使用无痕模式（避免显示个人信息）
```

**准备测试数据**：
- 使用可爱的狗狗照片（确保有使用权）
- 创建 3-5 个示例日记
- 确保日期和内容有意义

### 2. 截图工具

**macOS**:
- Cmd+Shift+4 - 区域截图
- Cmd+Shift+3 - 全屏截图
- [CleanShot X](https://cleanshot.com/) - 专业工具

**Windows**:
- Win+Shift+S - 截图工具
- [ShareX](https://getsharex.com/) - 免费，功能强大

**浏览器扩展**:
- [Awesome Screenshot](https://www.awesomescreenshot.com/)
- [Nimbus Screenshot](https://nimbusweb.me/screenshot.php)

### 3. 图片优化

```bash
# 使用 ImageOptim (Mac) 或 TinyPNG
# 压缩 PNG
pngquant --quality=65-80 screenshot.png

# 转换为 WebP
cwebp -q 80 screenshot.png -o screenshot.webp
```

---

## 🎨 视觉增强

### 添加注释

使用工具添加箭头、文字说明：
- [Skitch](https://evernote.com/products/skitch) (Mac)
- [Greenshot](https://getgreenshot.org/) (Windows)
- [Annotate](https://annotate.app/) (在线)

### 创建对比图

**Before/After 对比**：
```
┌─────────────┬─────────────┐
│   Before    │    After    │
│  (原始照片)  │  (生成日记)  │
└─────────────┴─────────────┘
```

### 创建功能展示图

**多屏展示**：
```
┌──────────┐ ┌──────────┐ ┌──────────┐
│  上传界面 │ │ 日记详情  │ │ 历史记录  │
└──────────┘ └──────────┘ └──────────┘
```

---

## 📊 技术展示

### 代码片段截图

**展示关键代码**：
1. 重试装饰器（`src/utils.py`）
2. 成本追踪（`src/cost_tracker.py`）
3. 文件验证（`src/file_validator.py`）

**工具**：
- [Carbon](https://carbon.now.sh/) - 美化代码截图
- [Ray.so](https://ray.so/) - 代码截图
- VS Code + 主题 + 字体

### 测试覆盖率截图

```bash
# 生成 HTML 覆盖率报告
pytest --cov=src --cov=app --cov-report=html

# 打开 htmlcov/index.html 并截图
```

### CI/CD Pipeline 截图

- GitHub Actions 运行成功的截图
- 显示所有测试通过
- 显示构建时间

---

## 📦 最终检查清单

### 截图文件命名

```
screenshots/
├── 01-homepage.png          # 主页
├── 02-upload-process.png    # 上传过程
├── 03-diary-detail.png      # 日记详情
├── 04-history.png           # 历史记录
├── 05-cost-dashboard.png    # 成本仪表板
├── demo-flow.gif            # 完整流程 GIF
└── code-highlights/
    ├── retry-logic.png      # 重试逻辑代码
    ├── cost-tracking.png    # 成本追踪代码
    └── test-coverage.png    # 测试覆盖率
```

### 图片规格

- **截图**: PNG 格式，1920x1080 或 1280x720
- **GIF**: 800px 宽度，< 5MB
- **代码截图**: PNG 格式，高对比度主题

### 更新 README

将截图添加到 README.md：

```markdown
## 📸 应用截图

### 主页 - 上传界面
![主页](screenshots/01-homepage.png)

### 日记详情
![日记详情](screenshots/03-diary-detail.png)

### 完整流程演示
![演示](screenshots/demo-flow.gif)
```

---

## 🚀 发布到作品集

### GitHub README

确保 README 包含：
- [ ] 项目徽章
- [ ] 演示 GIF
- [ ] 关键截图
- [ ] 演示链接（部署后）
- [ ] 技术栈说明
- [ ] 安装说明

### 个人网站/作品集

**项目卡片应包含**：
- 项目名称和简介
- 技术栈标签
- 演示 GIF 或截图
- GitHub 链接
- 演示链接（如果已部署）

**项目详情页应包含**：
- 完整的项目描述
- 技术挑战和解决方案
- 架构图
- 多张截图
- 代码示例
- 学到的经验

---

## 💡 专业提示

1. **保持一致性** - 所有截图使用相同的浏览器和分辨率
2. **使用真实数据** - 避免"Lorem ipsum"或明显的测试数据
3. **展示价值** - 每张截图都应该展示一个关键功能
4. **优化加载** - 压缩图片，使用 WebP 格式
5. **讲故事** - 截图顺序应该讲述一个完整的故事
6. **突出亮点** - 使用注释突出关键功能
7. **移动端** - 如果有响应式设计，展示移动端截图

---

## 📚 参考资源

- [GitHub README 最佳实践](https://github.com/matiassingers/awesome-readme)
- [如何创建完美的 GIF](https://blog.hubspot.com/marketing/create-animated-gif)
- [代码截图美化工具](https://carbon.now.sh/)
- [免费图片压缩](https://tinypng.com/)

---

完成这些演示材料后，你的作品集项目将更加专业和吸引人！
