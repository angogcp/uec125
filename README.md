# UEC125 学习平台 - 智能UEC考试准备平台

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 项目简介

UEC125 学习平台是专为UEC考生打造的智能化在线学习平台，通过AI辅助功能、个性化学习路径和智能分析，帮助学生高效备考，提升学习效果和考试成绩。

## ✨ 主要特色

### 🔥 核心功能（MVP 已实现）
- **多维度筛选系统**: 按年份、科目、章节、题型精准筛选题目
- **智能练习模式**: 顺序练习、随机练习、定时练习
- **实时进度跟踪**: 详细记录答题情况，可视化学习进度
- **OCR智能识别**: 支持上传图片/PDF答案，自动转换为文本
- **用户认证系统**: 支持邮箱注册、Google OAuth登录
- **响应式设计**: 完美适配手机、平板、电脑设备
- **年级自动升级**: 基于注册时间智能升级用户年级

### 🚀 AI增强功能（第二阶段）
- **AI智能解题助手**: 使用Deepseek API提供逐步解题指导
- **智能错题分析**: AI分析答题模式，识别薄弱环节
- **个性化学习建议**: 基于学习数据提供定制化建议
- **智能题目生成**: AI生成类似题目供额外练习

### 👨‍👩‍👧‍👦 家长监控功能（第三阶段）
- **学习进度监控**: 家长可查看孩子详细学习情况
- **隐私保护设置**: 三级隐私设置（开放/摘要/私密）
- **学习报告推送**: 自动生成周/月学习报告

## 📊 数据统计

- **练习题目**: 1,121+ 道题目
- **覆盖科目**: 数学、科学
- **年级范围**: 初一至高三
- **支持年份**: 2011-2020年真题

## 🛠️ 技术架构

### 后端技术栈
- **Web框架**: Flask 2.3.3
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **用户认证**: Flask-Login + Google OAuth
- **密码加密**: Flask-Bcrypt
- **邮件服务**: Flask-Mail
- **OCR处理**: Tesseract + Pillow
- **AI集成**: Deepseek API

### 前端技术栈
- **UI框架**: Bootstrap 5.3
- **图标库**: Font Awesome 6.0
- **数学公式**: MathJax 3.0
- **图表库**: Chart.js
- **响应式**: 移动优先设计

### 部署方案
- **开发环境**: Flask Development Server
- **生产环境**: Vercel 平台部署
- **容器化**: Docker 支持

## 🚀 快速开始

### 环境要求
- Python 3.8+
- pip包管理器
- 可选：Tesseract OCR

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/your-repo/uec125-platform.git
cd uec125-platform
```

2. **创建虚拟环境**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，配置必要的参数
```

5. **初始化数据库**
```bash
python init_db.py
```

6. **启动应用**
```bash
# 方式1：使用 run.py
python run.py

# 方式2：使用 app.py
python app.py

# 方式3：使用 Flask 命令
flask run
```

7. **访问应用**
打开浏览器访问：http://127.0.0.1:5100

### 演示账户
- **用户名**: demo
- **密码**: Demo123456

## 📁 项目结构

```
uec125/
├── app.py                  # Flask应用入口
├── run.py                  # 便捷启动脚本
├── init_db.py             # 数据库初始化
├── models.py              # 数据库模型
├── config.py              # 配置文件
├── requirements.txt       # Python依赖
├── .env.example          # 环境变量模板
├── .gitignore            # Git忽略文件
├── routes/               # 路由模块
│   ├── auth.py           # 用户认证
│   ├── main.py           # 主页面
│   ├── practice.py       # 练习功能
│   ├── dashboard.py      # 仪表板
│   └── api.py            # API接口
├── templates/            # HTML模板
│   ├── base.html         # 基础模板
│   ├── auth/             # 认证页面
│   ├── main/             # 主页面
│   ├── practice/         # 练习页面
│   └── dashboard/        # 仪表板页面
├── static/               # 静态资源
│   ├── css/              # 样式文件
│   ├── js/               # JavaScript
│   └── images/           # 图片资源
├── utils/                # 工具模块
│   ├── validators.py     # 数据验证
│   ├── security.py       # 安全工具
│   ├── email.py          # 邮件功能
│   ├── google_auth.py    # Google认证
│   ├── ocr_processor.py  # OCR处理
│   └── ai_helper.py      # AI助手
├── db/                   # 数据库文件
├── images/               # 题目图片资源
├── origin-DB-MD/         # 原始数据
└── temp_uploads/         # 临时上传目录
```

## 🔧 配置说明

### 环境变量配置

```bash
# Flask 配置
SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# 数据库配置
DATABASE_URL=sqlite:///db/uec125.db

# Google OAuth（可选）
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# 邮件服务（可选）
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Deepseek AI（可选）
DEEPSEEK_API_KEY=your-deepseek-api-key

# 文件上传
MAX_CONTENT_LENGTH=10485760  # 10MB
TESSERACT_CMD=tesseract
```

### 数据库配置

平台支持多种数据库：

- **开发环境**: SQLite（默认）
- **生产环境**: PostgreSQL（推荐）
- **云端部署**: 支持各种云数据库

## 📱 功能特性

### 用户管理
- ✅ 用户注册/登录
- ✅ Google OAuth 集成
- ✅ 邮箱验证
- ✅ 密码重置
- ✅ 个人资料管理
- ✅ 年级自动升级

### 练习系统
- ✅ 多维度题目筛选
- ✅ 多种练习模式
- ✅ 实时答题计时
- ✅ 即时答案反馈
- ✅ 错题集管理
- ✅ 学习进度跟踪

### 文件上传
- ✅ 支持图片、PDF、TXT格式
- ✅ OCR自动识别文字
- ✅ Markdown格式转换
- ✅ 用户确认机制
- ✅ 10MB文件大小限制

### 数据分析
- ✅ 学习统计报表
- ✅ 性能趋势分析
- ✅ 章节掌握情况
- ✅ 可视化图表展示
- ✅ 薄弱环节识别

### AI功能
- 🚧 智能解题助手
- 🚧 个性化学习建议
- 🚧 错题分析报告
- 🚧 类似题目推荐

### 家长功能
- 🚧 学习进度监控
- 🚧 成绩报告推送
- 🚧 隐私设置管理
- 🚧 学习计划制定

## 🌐 部署指南

### Vercel 部署（推荐）

1. **准备部署文件**
```bash
# vercel.json
{
  "version": 2,
  "builds": [
    {
      "src": "app.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "app.py"
    }
  ]
}
```

2. **环境变量配置**
在Vercel控制台配置生产环境变量

3. **数据库配置**
推荐使用PostgreSQL（Supabase免费版）

### Docker 部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "run.py"]
```

## 🤝 贡献指南

我们欢迎任何形式的贡献！

### 开发流程
1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 代码规范
- 遵循 PEP 8 Python 代码规范
- 使用有意义的变量和函数名
- 添加必要的注释和文档
- 编写单元测试

## 📈 发展路线图

### v1.0 - MVP 版本 ✅
- [x] 基础练习功能
- [x] 用户认证系统
- [x] 数据统计分析
- [x] 响应式界面设计

### v2.0 - AI 增强版本 🚧
- [ ] AI智能解题助手
- [ ] 个性化学习建议
- [ ] 智能错题分析
- [ ] 自适应学习路径

### v3.0 - 生态完善版本 📋
- [ ] 家长监控功能
- [ ] 社交学习功能
- [ ] 离线学习支持
- [ ] 移动应用开发

## 🐛 问题反馈

如果您发现任何问题或有功能建议：

1. 查看 [Issues](https://github.com/your-repo/issues) 是否已有相关问题
2. 如果没有，请创建新的 Issue
3. 详细描述问题或建议
4. 提供必要的截图或错误信息

## 📄 许可证

本项目采用 MIT 许可证。详情请见 [LICENSE](LICENSE) 文件。

## 👥 团队

- **项目经理/技术负责人**: Ango (angogcp@gmail.com)

## 🙏 致谢

感谢以下开源项目和服务：

- [Flask](https://flask.palletsprojects.com/) - Web框架
- [Bootstrap](https://getbootstrap.com/) - UI框架
- [MathJax](https://www.mathjax.org/) - 数学公式渲染
- [Chart.js](https://www.chartjs.org/) - 图表库
- [Font Awesome](https://fontawesome.com/) - 图标库
- [Tesseract](https://github.com/tesseract-ocr/tesseract) - OCR引擎

## 📞 联系我们

- **邮箱**: angogcp@gmail.com
- **项目地址**: https://github.com/your-repo/uec125-platform
- **演示地址**: https://your-demo-url.vercel.app

---

⭐ 如果这个项目对您有帮助，请给我们一个星标！

**让我们一起为UEC考生打造更好的学习体验！** 🎓✨