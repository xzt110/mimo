# StudyFlow Agent

面向大学生课程资料整理与考试复习的 AI Agent 原型项目。支持上传 PDF / DOCX / TXT / Markdown 课程资料，自动完成资料解析、知识点归纳、题目生成、复习计划和基于资料的答疑。

这个仓库适合作为 GitHub Demo、课程项目、AI Token 申请项目原型使用。

## 功能

- 课程资料上传与文本解析
- 文档分块与关键词索引
- 知识树、重点定义、公式、易混概念生成
- 选择题、判断题、简答题、代码题生成
- 根据考试日期和每日可用时间生成复习计划
- 基于上传资料的 RAG 式答疑
- 支持 OpenAI-compatible API，可配置为任意兼容接口
- 无 API Key 时自动使用本地模板模式，方便演示

## 项目结构

```text
studyflow-agent/
├── app.py                    # Streamlit Web 应用入口
├── requirements.txt          # Python 依赖
├── .env.example              # 环境变量示例
├── README.md
├── LICENSE
├── studyflow/
│   ├── agents.py             # 多 Agent 工作流
│   ├── config.py             # 配置读取
│   ├── document_loader.py    # 文件解析
│   ├── llm.py                # LLM 调用与本地 fallback
│   ├── rag.py                # 简易检索增强问答
│   └── utils.py
└── examples/
    └── ai_intro_notes.md     # 示例课程资料
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/yourname/studyflow-agent.git
cd studyflow-agent
```

### 2. 创建虚拟环境

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置 API Key（可选）

复制环境变量文件：

```bash
cp .env.example .env
```

填写：

```env
OPENAI_API_KEY=你的API_KEY
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

如果你使用其他 OpenAI-compatible 平台，只需要改 `OPENAI_BASE_URL` 和 `OPENAI_MODEL`。

不配置 API Key 也可以运行，但会使用本地模板模式，效果较弱。

### 5. 启动应用

```bash
streamlit run app.py
```

浏览器打开 Streamlit 显示的本地地址即可。

## 使用流程

1. 上传课程资料，例如 PDF、DOCX、TXT、Markdown。
2. 点击“生成知识整理”。
3. 设置考试日期、每日复习时间和课程难度。
4. 生成复习计划。
5. 生成练习题。
6. 在答疑区基于资料提问。

## Agent 设计

StudyFlow Agent 由多个子 Agent 协作完成：

1. **资料解析 Agent**：读取 PDF、DOCX、TXT、Markdown 等资料，进行清洗与切分。
2. **知识归纳 Agent**：生成章节知识树、重点定义、公式、易混概念和高频考点。
3. **题目生成 Agent**：根据资料生成练习题、答案和解析。
4. **复习规划 Agent**：结合考试日期、每日可用时间、课程难度生成复习安排。
5. **答疑陪练 Agent**：使用简易检索增强问答，从上传资料中找相关内容后回答问题。

## 适合在申请表中描述的版本

我构建了一个面向大学生课程复习场景的 AI 学习资料整理与考试复习 Agent。用户可以上传课件 PDF、课堂笔记、实验报告、题库和往年试卷，系统会自动解析资料、提炼知识树、生成高频考点、题目练习和动态复习计划，并支持基于资料的个性化答疑。项目采用多 Agent 协作流程，包括资料解析 Agent、知识归纳 Agent、题目生成 Agent、复习规划 Agent 和答疑陪练 Agent，重点解决大学生临近期末时资料分散、重点难找、复习计划难执行的问题。

## 后续规划

- 接入向量数据库，例如 Chroma、FAISS
- 增加 OCR 图片笔记识别
- 增加用户账号与课程库
- 支持导出 Word / PDF 复习资料
- 支持错题本与学习进度追踪
- 支持多课程复习优先级排序

## License

MIT
