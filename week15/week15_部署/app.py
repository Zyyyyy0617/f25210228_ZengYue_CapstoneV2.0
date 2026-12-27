# -*- coding: utf-8 -*-
"""W15 Streamlit 部署入口 · 华文小助手 Capstone v2.0

主线：国际中文教学「备课 + 批改 + 陪练」；整合 6 项学期技术：
  W6 双引擎 / W7 RAG / W9 工具调用 / W10 MCP / W11 多步规划 /
  W12 低代码智能体 / W13 情绪形象与小游戏 / W14 多模态 / W15 Streamlit 部署

依赖：pip install -r requirements.txt
运行：cd week15_部署 && streamlit run app.py        -> http://localhost:8501
端口占用：streamlit run app.py --server.port 8502
零密钥即可本地演示（需 Ollama + qwen2.5:0.5b + nomic-embed-text）；
配置 .env 后可切换云端引擎与多模态看图写话。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402  跨周导入 + 数据路径 + .env 加载

weekpath.load_env()
os.environ.setdefault("LOCAL_MAX_TOKENS", "250")  # 演示节奏：本地单次输出上限

import streamlit as st  # noqa: E402

ROOT = weekpath.ROOT
FACES = os.path.join(ROOT, "week13_小游戏", "faces")

st.set_page_config(
    page_title="华文小助手 v2.0 · 国际中文教学智能助手",
    page_icon="📚",
    layout="wide",
)

st.markdown("""
<style>
  .stApp { background: #F6F3EC; }
  .block-container { padding-top: 1.4rem; max-width: 1180px; }
  .hero {
    background: linear-gradient(100deg, #1F4E5F 0%, #2E6B7A 100%);
    color: #fff; padding: 1.3rem 1.8rem; border-radius: 14px; margin-bottom: 1rem;
  }
  .hero h1 { margin: 0; font-size: 1.75rem; letter-spacing: .03em; }
  .hero p { margin: .35rem 0 0; color: #E3F0F2; font-size: .95rem; }
  .card {
    background: #fff; border: 1px solid #E3DDD0; border-radius: 12px;
    padding: 1.1rem 1.3rem; margin: .6rem 0;
  }
  .accent { color: #1F4E5F; font-weight: 700; }
  .stButton > button {
    background: #1F4E5F; color: #fff; border: none; border-radius: 8px;
    padding: .5rem 1.4rem; font-weight: 600;
  }
  .stButton > button:hover { background: #2E6B7A; color: #fff; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>📚 华文小助手 v2.0 · Capstone</h1>
  <p>会备课、会批改、会陪练、能查词看图 —— 面向国际中文教师与 HSK3–4 学习者的一学期能力装配</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 产品定位")
    st.caption("主线：国际中文教学 · 备课 / 批改 / 陪练")
    st.markdown("**技术整合痕迹（6 项）**")
    for name, ref in [
        ("RAG 学科知识库", "W7 rag_qa.py"),
        ("双引擎与多步规划", "W6 llm.py + W11 planner_agent.py"),
        ("低代码三段式批改", "W12 feedback_agent.py"),
        ("情绪形象与小游戏", "W13 faces/ + subject_game.html"),
        ("工具调用与 MCP", "W9 tool_agent.py + W10 hsk_mcp_server.py"),
        ("多模态与 Streamlit 部署", "W14 multimodal.py + W15 app.py"),
    ]:
        st.markdown("- %s `(%s)`" % (name, ref))
    st.divider()
    has_key = bool(os.getenv("DEEPSEEK_API_KEY") and "your_" not in os.getenv("DEEPSEEK_API_KEY", ""))
    st.markdown("**当前引擎状态**")
    st.write("本地知识库：%s" % ("已就绪" if os.path.isdir(os.path.join(ROOT, "chroma_db")) else "待初始化"))
    st.write("云端密钥：%s" % ("已加载（来自本机 .env）" if has_key else "未配置（纯本地可演示）"))
    st.caption("密钥只存本机 .env，绝不入仓；真实学生数据须脱敏。")

tabs = st.tabs([
    "① 备课方案（主线）",
    "② 作文批改 · 情绪形象",
    "③ HSK 查词 · 工具/MCP",
    "④ 成语接龙陪练",
    "⑤ 多模态看图写话",
])

# ---------- Tab 1：备课方案（W7 RAG + W11 多步规划 + W6 双引擎） ----------
with tabs[0]:
    st.markdown('<div class="card"><span class="accent">一句话备课</span>：输入课文名，按「定要点 → 写目标 → 出教案 → 配练习」四步规划，'
                '检索《等级标准》与课文语料作为依据；可关闭 RAG 做幻觉对照。</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1.3, 2])
    with c1:
        lesson = st.text_input("输入课文名称", "愚公移山", key="lesson")
    with c2:
        engine = st.radio("引擎", ["本地优先", "云端优先"], index=0, horizontal=True, key="engine")
    with c3:
        use_rag = st.checkbox("启用知识库（RAG）", value=True, key="use_rag")
        auto_confirm = st.checkbox("自动执行（关闭则每步打印待人工确认）", value=True, key="auto_confirm")

    if st.button("生成备课方案", key="btn_plan"):
        prefer = "local" if engine == "本地优先" else "api"
        try:
            from rag_qa import retrieve
            from planner_agent import planner_agent

            if use_rag:
                with st.expander("🔍 检索到的学科语料片段（W7 RAG · 本地嵌入，数据不出本机）", expanded=False):
                    st.text(retrieve(lesson)[:1200])

            with st.spinner("正在检索知识库并规划四步备课方案…"):
                out = planner_agent(lesson, auto_confirm=auto_confirm, prefer=prefer)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(out)
            st.markdown('</div>', unsafe_allow_html=True)
            st.caption("技术留痕：W11 多步规划 · W7 RAG 检索 · W6 双引擎（prefer=%s 已透传）" % prefer)
        except Exception as e:
            st.error("运行失败：%s" % e)
            st.info("常见原因：本地 Ollama 未启动 / 未 `ollama pull qwen2.5:0.5b nomic-embed-text` / "
                    "云端密钥未设置。可在项目根目录运行 `python setup_check.py` 自检。")

# ---------- Tab 2：作文批改（W12 三段式 + W13 情绪形象） ----------
with tabs[1]:
    st.markdown('<div class="card"><span class="accent">三段式反馈</span>：按「优点 / 问题 / 修改建议」输出，'
                '每段附课文例句，涉分结论标【需教师复核】；末尾情绪标签驱动 L1 助教形象。</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns([3, 2])
    with col_a:
        sample_path = os.path.join(ROOT, "week12_低代码", "inputs", "essay_01_鼓励.txt")
        with open(sample_path, encoding="utf-8") as f:
            default_essay = f.read().strip()
        essay = st.text_area("学生作文（自编语料，无真实学生隐私）", default_essay, height=140, key="essay")
        emotion = st.selectbox("情绪标签", ["auto", "鼓励", "讲解", "纠错"], index=1,
                               help="auto = 按作文特征自动判定；也可指定标签验证 L1 形象映射", key="emotion")
        eng2 = st.radio("引擎", ["本地优先", "云端优先"], index=0, horizontal=True, key="engine2")
        if st.button("生成三段式反馈", key="btn_feedback"):
            from feedback_agent import evaluate

            prefer = "local" if eng2 == "本地优先" else "api"
            with st.spinner("正在按 HSK3–4 口径生成三段式反馈…"):
                fb, emo, tag = evaluate(essay, emotion, prefer=prefer)
            st.session_state["fb_result"] = (fb, emo, tag)
    with col_b:
        st.markdown("#### L1 助教形象（按标签选静态图）")
        fb_result = st.session_state.get("fb_result")
        emo = fb_result[1] if fb_result else "鼓励"
        face_path = os.path.join(FACES, "face_%s.png" % emo)
        if os.path.exists(face_path):
            st.image(face_path, width=150, caption="情绪标签：%s" % emo)
        else:
            st.warning("图片缺失，已回退纯文本气泡（L0 降级路径）")
        bubble = {"鼓励": "先肯定优点，再给可操作的修改建议。",
                  "讲解": "想一想：可以用「也」「然后」把短句连起来。",
                  "纠错": "逻辑或表达需要改一下，看提示调整就好。"}
        st.markdown('<div class="card"><b>%s</b><br>%s</div>' % (emo, bubble.get(emo, "")),
                    unsafe_allow_html=True)
        if fb_result:
            st.caption("引擎：%s" % fb_result[2])

    if fb_result:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(fb_result[0])
        st.markdown('</div>', unsafe_allow_html=True)

# ---------- Tab 3：HSK 查词（W9 工具调用 + W10 MCP） ----------
with tabs[2]:
    st.markdown('<div class="card"><span class="accent">工具调用轨迹</span>：模型输出 JSON 工具请求 → '
                '本地白名单函数执行 → 结果回喂；同一个 `生词表.csv` 也由 W10 MCP Server 对外提供。</div>',
                unsafe_allow_html=True)
    c4, c5 = st.columns([1.4, 2.6])
    with c4:
        word = st.text_input("输入词语（查 HSK 等级）", "把", key="word")
        if st.button("调用 hsk_level 工具", key="btn_tool"):
            from tool_agent import hsk_level, calc

            answer = hsk_level(word)
            st.session_state["tool_result"] = (word, answer, calc("3 + 4 * 2"))
        if "tool_result" in st.session_state:
            w, ans, calc_out = st.session_state["tool_result"]
            st.code('{"tool": "hsk_level", "args": ["%s"]}  →  "%s"' % (w, ans), language="json")
            st.code('{"tool": "calc", "args": ["3 + 4 * 2"]}  →  "%s"  (白名单 AST，不用 eval)' % calc_out,
                    language="json")
            st.success("执行结果：%s" % ans)
    with c5:
        import csv
        with open(weekpath.data_path("生词表.csv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        st.dataframe(rows, use_container_width=True, height=280)
        st.caption("MCP 服务启动：python week10_MCP/hsk_mcp_server.py（mcp 1.x/2.x 自适应，暴露 hsk_level / list_by_level）")

# ---------- Tab 4：成语接龙陪练（W13 小游戏 + L1 形象） ----------
with tabs[3]:
    st.markdown('<div class="card"><span class="accent">学科陪练</span>：接龙规则与 W13 实验 4 定稿一致'
                '（空输入 / 不足四字 / 重复 / 首字不符 / 接对），情绪标签驱动助教表情，含纯文本降级路径。</div>',
                unsafe_allow_html=True)
    if "game" not in st.session_state:
        st.session_state["game"] = {"last": "山", "score": 0,
                                    "used": ["愚公移山"], "emo": "鼓励", "tip": "请输入以「山」开头的成语"}
    g = st.session_state["game"]
    gc1, gc2 = st.columns([1, 3])
    with gc1:
        p = os.path.join(FACES, "face_%s.png" % g["emo"])
        if os.path.exists(p):
            st.image(p, width=140, caption="助教 · %s" % g["emo"])
        else:
            st.caption("🙂 纯文本降级（L0）")
    with gc2:
        st.markdown("### 当前成语：**%s**" % g["used"][-1])
        st.caption("得分：%d ｜ 已用 %d 个成语" % (g["score"], len(g["used"])))
        ans = st.text_input("接一个成语（首字 = 上一成语尾字）", placeholder="如：山高水长", key="game_input")
        if st.button("提交接龙", key="btn_game"):
            w = ans.strip()
            if not w:
                g.update(emo="讲解", tip="请输入一个成语")
            elif len(w) < 4:
                g.update(emo="讲解", tip="成语一般为 4 个字，请检查")
            elif w in g["used"]:
                g.update(emo="纠错", tip="这个成语已经用过啦，换一个")
            elif w[0] == g["last"]:
                g["score"] += 10
                g["used"].append(w)
                g["last"] = w[-1]
                g.update(emo="鼓励", tip="✓ 接对了！下一字是「%s」" % g["last"])
            else:
                g.update(emo="纠错", tip="✗ 首字应为「%s」" % g["last"])
        st.info("%s ｜ 情绪：%s" % (g["tip"], g["emo"]))
    html_path = os.path.join(ROOT, "week13_小游戏", "subject_game.html")
    with open(html_path, "rb") as f:
        st.download_button("下载独立 HTML 版（双击浏览器即玩）", f.read(),
                           file_name="subject_game.html", mime="text/html")

# ---------- Tab 5：多模态看图写话（W14，可选云端） ----------
with tabs[4]:
    st.markdown('<div class="card"><span class="accent">看图写话</span>：图像理解走 W14 `multimodal.py`'
                '（需 DASHSCOPE_API_KEY）；未配置密钥时展示自编样例题，保证零密钥也可完整路演。</div>',
                unsafe_allow_html=True)
    mc1, mc2 = st.columns([1, 2])
    with mc1:
        pic = weekpath.data_path("pic1.jpg")
        if os.path.exists(pic):
            st.image(pic, caption="课堂自编素材（无学生肖像）", width=280)
    with mc2:
        if st.button("生成看图写话题", key="btn_vl"):
            key = os.getenv("DASHSCOPE_API_KEY", "")
            if key and "your_" not in key:
                try:
                    from multimodal import image_to_exercise
                    with st.spinner("调用视觉模型 qwen3-vl-plus…"):
                        st.session_state["vl_out"] = image_to_exercise(pic)
                    st.session_state["vl_tag"] = "云端 qwen3-vl-plus"
                except Exception as e:
                    st.session_state["vl_out"] = "【云端调用失败，已展示样例题】%s" % e
                    st.session_state["vl_tag"] = "样例兜底"
            else:
                st.session_state["vl_out"] = (
                    "**题目（看图写话 · HSK3–4）**：观察图片，用 5–8 句话描述图中的场景，"
                    "试着用上「有……」「也」「然后」。\n\n"
                    "**评分要点**：① 句子完整，能说清人物与地点；② 正确使用至少 2 个连接词；"
                    "③ 不编造图中没有的信息。\n\n"
                    "> 配置 DASHSCOPE_API_KEY 后，点击本按钮将调用 qwen3-vl-plus 实时生成题目与评分要点。")
                st.session_state["vl_tag"] = "零密钥样例（云端链路预留）"
        if "vl_out" in st.session_state:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(st.session_state["vl_out"])
            st.markdown('</div>', unsafe_allow_html=True)
            st.caption("引擎：%s" % st.session_state.get("vl_tag", ""))

st.divider()
st.caption("华文小助手 v2.0 · 407P1122 期末考核 Capstone · 本地优先 / 云端兜底 · "
           "所有教学语料为课程公开材料与自编样例，无真实学生隐私数据。")
