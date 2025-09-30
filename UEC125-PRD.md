
# UEC124 学习平台 - 产品需求文档 (PRD)

## 1. 产品概述

### 1.1 产品愿景
创建一个智能化的UEC考试学习平台，帮助学生高效备考，通过个性化学习路径和AI辅助功能，提升学习效果和考试成绩。

### 1.2 产品定位
面向UEC考生的在线学习练习平台，专注于数学和科学科目的题库练习、智能分析和个性化学习建议。

### 1.3 目标用户
- **主要用户**: UEC考生（初中一年级至高中三年级）
- **次要用户**: 家长、教师
- **用户年龄**: 13-18岁
- **技术水平**: 基础到中等

## 2. 用户画像与需求分析

### 2.1 核心用户画像

#### 用户画像1: 初中生小明
- **年龄**: 14岁，初二学生
- **学习特点**: 需要基础巩固，喜欢游戏化学习
- **痛点**: 数学基础薄弱，需要大量练习
- **需求**: 分章节练习，即时反馈，进度跟踪

#### 用户画像2: 高中生小华
- **年龄**: 17岁，高二学生
- **学习特点**: 目标明确，需要高效备考
- **痛点**: 时间紧张，需要针对性练习
- **需求**: 模拟考试，弱点分析，学习建议

#### 用户画像3: 关心孩子的家长
- **角色**: 学生家长
- **关注点**: 孩子学习进度和成绩提升
- **需求**: 学习报告，进度监控，学习建议

### 2.2 用户故事

#### 核心用户故事
1. **作为学生**，我希望能够按照年份、科目、章节筛选题目，以便进行有针对性的练习
2. **作为学生**，我希望看到我的练习记录和错题统计，以便了解自己的学习进度
3. **作为学生**，我希望获得个性化的学习建议，以便提高薄弱环节
4. **作为家长**，我希望查看孩子的学习报告，以便了解学习情况

## 3. 技术架构

### 3.1 技术栈
- **后端框架**: Flask (Python)
- **数据库**: SQLite (现有) → PostgreSQL (生产环境)
- **前端技术**: HTML5, CSS3, JavaScript, Bootstrap
- **数学公式渲染**: MathJax
- **图表库**: Chart.js
- **部署**: Docker + Nginx

### 3.2 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端界面      │    │   Flask应用     │    │   数据库层      │
│                 │    │                 │    │                 │
│ - 用户界面      │◄──►│ - 路由控制      │◄──►│ - 用户数据      │
│ - 题目展示      │    │ - 业务逻辑      │    │ - 题目数据      │
│ - 结果分析      │    │ - API接口       │    │ - 练习记录      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 3.3 数据库设计

#### 现有数据库结构分析
基于现有的 `uec125.db` (includes both math and science questions)，包含以下表结构：

1. **Subjects表** (4条记录)
   - id, name, created_at
   - 存储科目信息（数学、科学等）

2. **Chapters表** (200条记录)  
   - id, subject_id, name, created_at
   - 存储章节信息，关联到科目

4. **Questions表** (1121条记录)
   - id, section_id, question_type, year, question_text, options, answer, explanation, created_at
   - 存储题目详细信息

   **Note**: Sections are sub-topics of chapters and will be kept as sub-categories for organizational purposes, but filtering for practice questions will be done at the chapter level only.
#### 需要新增的表结构

```sql
-- 用户表
CREATE TABLE Users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE,
    email VARCHAR(100),
    password_hash VARCHAR(255),
    grade_level VARCHAR(10),
    created_at TIMESTAMP,
    last_login TIMESTAMP,
    registration_year INTEGER, -- 注册年份，用于年级自动升级
    grade_last_updated TIMESTAMP -- 年级最后更新时间
);

-- 练习记录表
CREATE TABLE PracticeRecords (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    question_id INTEGER,
    answer_given TEXT,
    is_correct BOOLEAN,
    time_spent INTEGER, -- 秒
    created_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(id),
    FOREIGN KEY (question_id) REFERENCES Questions(id)
);

-- 学习会话表
CREATE TABLE StudySessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    session_name VARCHAR(100),
    filters JSON, -- 存储筛选条件
    total_questions INTEGER,
    correct_answers INTEGER,
    total_time INTEGER,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(id)
);

-- 用户偏好设置表
CREATE TABLE UserPreferences (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    theme VARCHAR(20) DEFAULT 'light',
    language VARCHAR(10) DEFAULT 'zh',
    notifications_enabled BOOLEAN DEFAULT true,
    privacy_level VARCHAR(20) DEFAULT 'open', -- 隐私级别：open, summary, private
    parent_notifications BOOLEAN DEFAULT true,
    share_detailed_progress BOOLEAN DEFAULT true,
    FOREIGN KEY (user_id) REFERENCES Users(id)
);

-- 文件上传处理表
CREATE TABLE FileUploads (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    question_id INTEGER,
    original_filename VARCHAR(255),
    file_size INTEGER,
    file_type VARCHAR(50),
    ocr_content TEXT, -- OCR转换后的Markdown内容
    user_confirmed BOOLEAN DEFAULT false,
    processed_at TIMESTAMP,
    created_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(id),
    FOREIGN KEY (question_id) REFERENCES Questions(id)
);
```

## 4. 功能规格说明

### 4.1 MVP功能 (第一阶段)

#### 4.1.1 用户认证系统
- **用户注册**: 邮箱/用户名注册，年级选择
- **年级进度管理**: 系统根据注册时间自动升级用户年级（每年9月自动升级到下一年级）
- **用户登录**: 支持记住登录状态，集成Google账户登录
- **邮箱验证**: 注册后发送验证邮件，使用免费邮件服务（如Gmail SMTP）
- **密码重置**: 通过邮箱验证码重置密码，安全链接有效期24小时
- **用户资料**: 基本信息管理，年级更新确认

#### 4.1.2 题目筛选与练习系统
- **多维度筛选**:
  - 年份筛选: 2011-2020年
  - 科目筛选: 数学、科学
  - 年级筛选: 初一至高三
  - 章节筛选: 基于现有章节结构
  - 题型筛选: 选择题、作答题（须提供输入框和回答上传文件，支持images、PDF和TXT格式，最大10MB）
    - **文件处理**: 上传文件将通过OCR转换为Markdown格式，用户确认后存储到数据库，供后续LLM分析验证答案准确性
- **练习模式**:
  - 顺序练习: 按筛选条件顺序做题
  - 随机练习: 随机抽取题目
  - 定时练习: 设置练习时间限制
- **题目展示**:
  - MathJax渲染数学公式
  - 图片正确显示
  - 选项清晰展示
  - 答题计时功能

#### 4.1.3 练习记录与统计
- **实时记录**: 每道题的答题情况
- **统计分析**:
  - 正确率统计
  - 各章节表现
  - 答题时间分析
  - 错题集合
- **进度跟踪**: 学习进度可视化

#### 4.1.4 基础UI界面
- **响应式设计**: 支持手机、平板、电脑
- **清新简洁风格**: 符合学生审美
- **直观导航**: 易于使用的界面布局

### 4.2 第二阶段功能 (AI增强)
**AI Technology Recommendations:**

For implementing AI features in this phase, we recommend using:
- Natural Language Processing: Models like GPT series for generating explanations or adaptive learning paths.
- Machine Learning Frameworks: TensorFlow or PyTorch for performance analysis and recommendation systems.

However, these AI enhancements are planned for post-MVP stages and are not required for the initial Minimum Viable Product (MVP).

- **AI智能分析**: 
  - 答题模式识别
  - 知识点掌握度评估
  - 学习习惯分析
- **个性化建议**:
  - 薄弱环节识别
  - 学习路径推荐
  - 练习计划制定
- **智能报告**:
  - 周/月学习报告
  - 进步趋势分析
  - 对比分析

#### 4.2.2 AI智能解题助手 (优先开发功能，使用Deepseek API)
- **步骤指导**: 逐步解题提示
- **概念解释**: 相关知识点说明
- **类似题目推荐**: 举一反三练习
- **解题技巧**: 方法总结和技巧提示

#### 4.2.3 AI题目生成
- **基于现有题库学习**: 分析题目模式
- **新题目生成**: 创建类似难度和类型的题目
- **难度调节**: 根据用户水平调整题目难度
- **质量控制**: 确保生成题目的准确性

#### 4.2.4 智能练习与模拟考试
- **自适应练习**: 根据表现调整题目难度
- **模拟考试**: 真实考试环境模拟
- **考试分析**: 详细的考试表现分析
- **预测评分**: 基于练习表现预测考试成绩

### 4.3 第三阶段功能 (生态完善)

#### 4.3.1 学习资源与内容库
- **知识点总结**: 各章节重点整理
- **公式手册**: 常用公式快速查询
- **视频教程**: 重难点视频讲解
- **学习笔记**: 用户自定义笔记功能

#### 4.3.2 家长监控
- 家长账户关联学生账户（家长登录后通过指定学生账户进行连接）
- 查看学生学习进度和成绩报告
- **进度提醒**: 学习计划提醒功能
- **成绩分析**: 详细的成绩变化趋势

#### 4.3.3 社交学习功能
- **学习小组**: 同年级学生组队学习
- **排行榜**: 激励性的成绩排名
- **讨论区**: 题目讨论和经验分享
- **学习挑战**: 定期学习挑战活动

## 5. UI/UX设计要求

### 5.1 设计原则
- **简洁明了**: 界面简洁，功能明确
- **用户友好**: 符合学生使用习惯
- **视觉舒适**: 护眼配色，长时间使用不疲劳
- **响应迅速**: 快速加载，流畅交互

### 5.2 视觉风格
- **整体风格**: 清新简洁，科技感与教育感结合
- **色彩方案**: 
  - 主色调: 蓝色系 (#2196F3)
  - 辅助色: 绿色 (#4CAF50) 表示正确，红色 (#F44336) 表示错误
  - 背景色: 浅灰色 (#F5F5F5)
- **字体**: 
  - 中文: 思源黑体 / 微软雅黑
  - 英文: Roboto / Arial
  - 数学公式: 通过MathJax渲染

  所有页面用中文显示

### 5.3 界面布局
- **顶部导航**: Logo、主要功能入口、用户信息
- **侧边栏**: 筛选条件、功能菜单
- **主内容区**: 题目展示、练习界面
- **底部**: 版权信息、帮助链接

### 5.4 国际化与本地化
- 支持多语言界面（计划支持中文和英文，但MVP仅关注中文）
- 内容本地化
- **交互设计**: 逐步解题提示
- **概念解释**: 相关知识点说明
- **类似题目推荐**: 举一反三练习
- **解题技巧**: 方法总结和技巧提示

#### 4.2.3 AI题目生成
- **基于现有题库学习**: 分析题目模式
- **新题目生成**: 创建类似难度和类型的题目
- **难度调节**: 根据用户水平调整题目难度
- **质量控制**: 确保生成题目的准确性

#### 4.2.4 智能练习与模拟考试
- **自适应练习**: 根据表现调整题目难度
- **模拟考试**: 真实考试环境模拟
- **考试分析**: 详细的考试表现分析
- **预测评分**: 基于练习表现预测考试成绩

### 4.3 第三阶段功能 (生态完善)

#### 4.3.1 学习资源与内容库
- **知识点总结**: 各章节重点整理
- **公式手册**: 常用公式快速查询
- **视频教程**: 重难点视频讲解
- **学习笔记**: 用户自定义笔记功能

#### 4.3.2 家长监控
- 家长账户关联学生账户（家长登录后通过指定学生账户进行连接）
- 查看学生学习进度和成绩报告
- **进度提醒**: 学习计划提醒功能
- **成绩分析**: 详细的成绩变化趋势

#### 4.3.3 社交学习功能
- **学习小组**: 同年级学生组队学习
- **排行榜**: 激励性的成绩排名
- **讨论区**: 题目讨论和经验分享
- **学习挑战**: 定期学习挑战活动

## 5. UI/UX设计要求

### 5.1 设计原则
- **简洁明了**: 界面简洁，功能明确
- **用户友好**: 符合学生使用习惯
- **视觉舒适**: 护眼配色，长时间使用不疲劳
- **响应迅速**: 快速加载，流畅交互

### 5.2 视觉风格
- **整体风格**: 清新简洁，科技感与教育感结合
- **色彩方案**: 
  - 主色调: 蓝色系 (#2196F3)
  - 辅助色: 绿色 (#4CAF50) 表示正确，红色 (#F44336) 表示错误
  - 背景色: 浅灰色 (#F5F5F5)
- **字体**: 
  - 中文: 思源黑体 / 微软雅黑
  - 英文: Roboto / Arial
  - 数学公式: 通过MathJax渲染

  所有页面用中文显示

### 5.3 界面布局
- **顶部导航**: Logo、主要功能入口、用户信息
- **侧边栏**: 筛选条件、功能菜单
- **主内容区**: 题目展示、练习界面
- **底部**: 版权信息、帮助链接

### 5.4 交互设计
- **答题反馈**: 即时的正确/错误提示
- **进度指示**: 清晰的练习进度显示
- **加载状态**: 友好的加载动画
- **错误处理**: 清晰的错误信息提示

## 6. 数据管理计划

### 6.1 现有数据迁移
- **数据清理**: 检查现有1121道题目的数据质量
- **图片处理**: 优化images文件夹中的图片资源
- **格式标准化**: 统一题目格式和选项结构
- **数据验证**: 确保所有题目都有正确的关联关系

### 6.2 数据更新与维护
- 定期更新题库
- 用户数据备份
- 系统日志记录
- New questions will be provided later from UEC official releases and integrated into the database.
- **年份扩展**: 定期从UEC官方获取最新考试题目并更新到题库
- **高年级内容**: 添加高中阶段的题目
- **答案解析**: 为现有题目添加详细解析
- **内容版权**: 应用提供免费访问，无需额外许可证要求

### 6.5 数据安全
- **备份策略**: 定期数据备份
- **用户隐私**: 遵循数据保护法规
- **访问控制**: 合理的数据访问权限
- **数据加密**: 敏感信息加密存储

### 6.4 年级自动升级系统
- **升级逻辑**: 每年9月自动检查并升级用户年级
- **升级规则**: 基于用户注册日期计算应升级的年级数
- **用户确认**: 系统升级前发送通知，用户可确认或手动调整
- **特殊情况**: 支持跳级、留级等特殊情况的手动调整
- **历史记录**: 保留年级变更历史，用于数据分析

## 7. 性能要求

### 7.1 响应时间
- **页面加载**: < 2秒
- **题目切换**: < 1秒  
- **搜索筛选**: < 1秒
- **数据保存**: < 0.5秒

### 7.2 并发支持
- **注册用户总数**: 支持500+用户
- **同时在线用户**: 支持100+并发用户
- **数据库连接**: 优化连接池配置
- **缓存策略**: 合理使用缓存提升性能

### 7.3 兼容性
- **浏览器支持**: Chrome, Firefox, Safari, Edge
- **移动设备**: iOS Safari, Android Chrome
- **屏幕分辨率**: 320px - 1920px+

## 8. 安全要求

### 8.1 用户认证
- **密码安全**: 强密码策略，密码哈希存储
- **会话管理**: 安全的会话令牌
- **登录保护**: 防止暴力破解
- **Google OAuth**: 集成Google账户登录，简化注册流程

### 8.2 数据保护
- **输入验证**: 防止SQL注入和XSS攻击
- **HTTPS**: 全站HTTPS加密
- **敏感数据**: 个人信息加密存储

## 9. 部署与运维

### 9.1 部署环境
- **开发环境**: 本地Flask开发服务器
- **测试环境**: Docker容器化部署
- **生产环境**: Vercel平台部署

### 9.2 监控与日志
- **应用监控**: 性能指标监控
- **错误日志**: 详细的错误记录
- **用户行为**: 学习行为数据分析

## 10. 项目时间表

- **MVP版本**: 尽快部署，没有确认的具体时间表
- **第二阶段 (AI增强)**: MVP完成后，根据需求和资源情况推进
- **第三阶段 (生态完善)**: 第二阶段完成后推进

## 11. 风险评估

### 11.1 技术风险
- **AI功能复杂度**: 可能需要更多开发时间
- **性能瓶颈**: 大量用户时的性能问题
- **数据质量**: 现有题目数据可能需要大量清理

### 11.2 业务风险
- **用户接受度**: 学生对新平台的接受程度
- **竞争压力**: 市场上类似产品的竞争
- **内容版权**: 题目内容的版权问题

### 11.3 缓解措施
- **分阶段开发**: 降低技术实现风险
- **用户测试**: 早期用户反馈收集
- **法律咨询**: 确保内容使用合规

## 12. 成功指标

### 12.1 用户指标
- **注册用户数**: 目标500+用户
- **日活跃用户**: 目标100+DAU
- **用户留存率**: 7日留存率>50%

### 12.2 学习效果指标
- **练习完成率**: >80%
- **正确率提升**: 平均提升15%+
- **学习时长**: 平均每日30分钟+

### 12.3 技术指标
- **系统可用性**: >99%
- **响应时间**: <2秒
- **错误率**: <1%

---

## 附录

### A. 现有数据资源
- **数据库**: `db/uec125.db` (SQLite格式, includes both math and science questions)
- **图片资源**: `images/` 文件夹 (150+ 图片文件)
- **原始数据**: `origin-DB-MD/` 文件夹 (Markdown格式题目)

### B. 技术参考
- **Flask文档**: https://flask.palletsprojects.com/
- **MathJax文档**: https://docs.mathjax.org/
- **Bootstrap文档**: https://getbootstrap.com/docs/

### C. 联系信息
- **产品/技术/项目经理**: Ango (angogcp@gmail.com)

---

*文档版本: v2.0*  
*最后更新: 2025年1月*  
*下次审核: 2025年2月*