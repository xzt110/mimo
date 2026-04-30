from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .config import get_settings
from .llm import LLMClient
from .rag import SimpleRAGIndex
from .utils import limit_chars


@dataclass
class StudyProfile:
    course_name: str
    exam_date: date | None
    daily_hours: float
    difficulty: str


class StudyFlowAgents:
    def __init__(self) -> None:
        self.llm = LLMClient()
        self.settings = get_settings()

    def summarize_knowledge(self, course_name: str, material_text: str) -> str:
        system = "你是一个严谨的大学课程复习资料整理 Agent，擅长把课程资料整理成考试可用的结构化笔记。"
        user = f"""
课程名称：{course_name}

请根据以下课程资料，生成结构化复习资料，要求：
1. 章节知识树
2. 高频考点
3. 重点定义
4. 重要公式或模型
5. 易混概念对比
6. 可能出现的简答题方向
7. 用中文输出，适合大学生期末复习

课程资料：
{limit_chars(material_text, self.settings.max_context_chars)}
""".strip()
        return self.llm.generate(system, user, temperature=0.2)

    def generate_questions(self, course_name: str, material_text: str, question_count: int = 12) -> str:
        system = "你是一个考试命题 Agent，负责根据课程资料生成高质量练习题、答案和解析。"
        user = f"""
课程名称：{course_name}

请根据以下课程资料生成 {question_count} 道练习题，要求：
- 包含选择题、判断题、填空题、简答题；如果资料涉及编程，可加入代码题
- 每题都要有答案
- 每题都要有简短解析
- 标注考察知识点
- 不要编造明显超出资料范围的内容

课程资料：
{limit_chars(material_text, self.settings.max_context_chars)}
""".strip()
        return self.llm.generate(system, user, temperature=0.4)

    def make_review_plan(self, profile: StudyProfile, knowledge_summary: str) -> str:
        system = "你是一个复习规划 Agent，擅长把课程内容拆成可执行的每日计划。"
        exam_text = profile.exam_date.isoformat() if profile.exam_date else "未指定"
        user = f"""
课程名称：{profile.course_name}
考试日期：{exam_text}
每日可用复习时间：{profile.daily_hours} 小时
课程难度：{profile.difficulty}

请根据以下知识整理生成复习计划，要求：
1. 分阶段安排：通读、理解、刷题、背诵、模拟、查漏补缺
2. 每天给出具体任务
3. 标注优先级
4. 给出拖延或未完成时的调整策略
5. 输出简洁但可执行

知识整理：
{limit_chars(knowledge_summary, self.settings.max_context_chars)}
""".strip()
        return self.llm.generate(system, user, temperature=0.3)

    def answer_question(self, course_name: str, material_text: str, question: str) -> str:
        index = SimpleRAGIndex(material_text)
        contexts = index.search(question, top_k=5)
        context_text = "\n\n---\n\n".join(contexts)
        system = "你是一个课程答疑陪练 Agent。你必须优先基于给定资料回答，资料不足时明确说明不足。"
        user = f"""
课程名称：{course_name}
学生问题：{question}

相关资料片段：
{limit_chars(context_text, self.settings.max_context_chars)}

请回答学生问题，要求：
- 先给结论
- 再解释原因
- 如果适合考试作答，请给一个简洁考试版答案
- 如果资料不足，请说明需要补充什么资料
""".strip()
        return self.llm.generate(system, user, temperature=0.2)
