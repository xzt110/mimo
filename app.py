from __future__ import annotations

from datetime import date

import streamlit as st

from studyflow.agents import StudyFlowAgents, StudyProfile
from studyflow.document_loader import load_uploaded_file
from studyflow.utils import merge_texts

st.set_page_config(
    page_title="StudyFlow Agent",
    page_icon="📚",
    layout="wide",
)

st.title("StudyFlow Agent")
st.caption("面向大学生课程资料整理与考试复习的 AI Agent 原型")

if "material_text" not in st.session_state:
    st.session_state.material_text = ""
if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []
if "knowledge_summary" not in st.session_state:
    st.session_state.knowledge_summary = ""
if "questions" not in st.session_state:
    st.session_state.questions = ""
if "review_plan" not in st.session_state:
    st.session_state.review_plan = ""

agents = StudyFlowAgents()

with st.sidebar:
    st.header("课程设置")
    course_name = st.text_input("课程名称", value="人工智能导论")
    exam_date = st.date_input("考试日期", value=None)
    daily_hours = st.slider("每日可用复习时间（小时）", min_value=0.5, max_value=8.0, value=2.0, step=0.5)
    difficulty = st.selectbox("课程难度", ["普通", "偏难", "很难", "只求及格", "冲刺高分"], index=1)
    question_count = st.slider("生成题目数量", min_value=5, max_value=30, value=12, step=1)

    st.divider()
    if agents.llm.available:
        st.success("已检测到 API Key，将使用大模型生成。")
    else:
        st.warning("未检测到 API Key，当前为本地模板演示模式。")

uploaded_files = st.file_uploader(
    "上传课程资料",
    type=["pdf", "docx", "txt", "md", "markdown"],
    accept_multiple_files=True,
)

if uploaded_files:
    docs = []
    errors = []
    for file in uploaded_files:
        try:
            doc = load_uploaded_file(file.name, file)
            docs.append(doc)
        except Exception as exc:
            errors.append(f"{file.name}: {exc}")

    if docs:
        st.session_state.loaded_files = [doc.filename for doc in docs]
        st.session_state.material_text = merge_texts(
            [f"# 文件：{doc.filename}\n\n{doc.text}" for doc in docs]
        )
        st.success(f"已解析 {len(docs)} 个文件：" + "、".join(st.session_state.loaded_files))

    if errors:
        st.error("部分文件解析失败：\n" + "\n".join(errors))

if not st.session_state.material_text:
    st.info("请先上传课程资料。你也可以使用 examples/ai_intro_notes.md 测试项目。")
else:
    with st.expander("查看已解析文本预览", expanded=False):
        st.text_area("资料文本", value=st.session_state.material_text[:5000], height=300)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("生成知识整理", use_container_width=True):
            with st.spinner("知识归纳 Agent 正在整理资料..."):
                st.session_state.knowledge_summary = agents.summarize_knowledge(
                    course_name=course_name,
                    material_text=st.session_state.material_text,
                )

    with col2:
        if st.button("生成练习题", use_container_width=True):
            with st.spinner("题目生成 Agent 正在命题..."):
                st.session_state.questions = agents.generate_questions(
                    course_name=course_name,
                    material_text=st.session_state.material_text,
                    question_count=question_count,
                )

    with col3:
        if st.button("生成复习计划", use_container_width=True):
            with st.spinner("复习规划 Agent 正在制定计划..."):
                base_summary = st.session_state.knowledge_summary or st.session_state.material_text
                profile = StudyProfile(
                    course_name=course_name,
                    exam_date=exam_date if isinstance(exam_date, date) else None,
                    daily_hours=daily_hours,
                    difficulty=difficulty,
                )
                st.session_state.review_plan = agents.make_review_plan(profile, base_summary)

    tab1, tab2, tab3, tab4 = st.tabs(["知识整理", "练习题", "复习计划", "资料答疑"])

    with tab1:
        if st.session_state.knowledge_summary:
            st.markdown(st.session_state.knowledge_summary)
            st.download_button(
                "下载知识整理 Markdown",
                data=st.session_state.knowledge_summary,
                file_name=f"{course_name}_知识整理.md",
                mime="text/markdown",
            )
        else:
            st.write("点击上方“生成知识整理”。")

    with tab2:
        if st.session_state.questions:
            st.markdown(st.session_state.questions)
            st.download_button(
                "下载练习题 Markdown",
                data=st.session_state.questions,
                file_name=f"{course_name}_练习题.md",
                mime="text/markdown",
            )
        else:
            st.write("点击上方“生成练习题”。")

    with tab3:
        if st.session_state.review_plan:
            st.markdown(st.session_state.review_plan)
            st.download_button(
                "下载复习计划 Markdown",
                data=st.session_state.review_plan,
                file_name=f"{course_name}_复习计划.md",
                mime="text/markdown",
            )
        else:
            st.write("点击上方“生成复习计划”。")

    with tab4:
        question = st.text_input("输入你想问的问题", placeholder="例如：A* 算法和贪心搜索有什么区别？")
        if st.button("基于资料回答", use_container_width=True) and question.strip():
            with st.spinner("答疑陪练 Agent 正在检索资料并回答..."):
                answer = agents.answer_question(course_name, st.session_state.material_text, question)
                st.markdown(answer)
