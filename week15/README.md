# 华文小助手 v2.0 · Capstone（国际中文教学智能助手）

> 407P1122《人工智能在学习环境中的应用与实践》· 期末考核 Capstone v2.0
> 作者：f25210228 曾悦（汉语国际教育·双语教学）｜仓库：`f25210228_ZengYue_CapstoneV2.0`（GitHub 仓库名不支持中文，对应 f25210228 曾悦）｜tag：`v2.0`
> 一句话定位：**会备课、会批改、会陪练、能查词看图** —— 把 W6–W14 的一学期产出装进一个能演示、能复现、能写进作品集的完整产品。

## 一、安装

```bash
# 1) Python 3.10+（本机实测 Python 3.13）
cd week15
python -m pip install -r requirements.txt

# 2) 本地模型（零密钥即可跑通全部核心演示）
ollama pull qwen2.5:0.5b
ollama pull nomic-embed-text

# 3) 可选：云端增强（仅本人本机配置，绝不提交）
#    复制 .env.example 为 .env，填入自己的 DEEPSEEK_API_KEY / DASHSCOPE_API_KEY
#    .env 已在 .gitignore 中；不要截图含密钥的终端
```

## 二、启动

```bash
cd week15_部署
streamlit run app.py                       # → http://localhost:8501
# 端口占用：streamlit run app.py --server.port 8502
```

打开浏览器后按 5 个标签页演示：

| 标签 | 操作 | 调用的学期技术 |
|---|---|---|
| ① 备课方案（主线） | 输入《愚公移山》→ 选引擎 / RAG 开关 → 点「生成备课方案」 | W7 RAG + W11 多步规划 + W6 双引擎（prefer 透传） |
| ② 作文批改 · 情绪形象 | 贴入自编作文 → 选情绪标签 → 点「生成三段式反馈」 | W12 三段式 + 防注入过滤 + W13 L1 形象 |
| ③ HSK 查词 · 工具/MCP | 输入「把」→ 点「调用 hsk_level 工具」 | W9 JSON 工具调用 + 白名单 AST + W10 MCP 同源词表 |
| ④ 成语接龙陪练 | 输入「山高水长」→ 提交；再输入「山清水秀」看纠错表情 | W13 判定边界 + 情绪→表情映射 + 纯文本降级 |
| ⑤ 多模态看图写话 | 点「生成看图写话题」 | W14 图像理解（零密钥给样例题；配 DASHSCOPE_API_KEY 走 qwen3-vl-plus） |

其他可独立运行的入口：

```bash
python week07_RAG/rag_qa.py                    # RAG 知识库问答
python week11_智能体/planner_agent.py 愚公移山   # 备课规划
python week12_低代码/feedback_agent.py         # 作文三段式反馈
python week10_MCP/hsk_mcp_server.py            # HSK 词汇 MCP 服务
双击 week13_小游戏/subject_game.html            # 独立 HTML 小游戏
```

### 演示视频（交付物③）

- 本地文件：[演示视频_2分钟.mp4](演示视频_2分钟.mp4)（1 分 43 秒，1280×720，真机录屏，含同步讲解字幕；无密钥与账号画面）
- 线上链接（仓库内可直接在线播放）：https://github.com/Zyyyyy0617/f25210228_ZengYue_CapstoneV2.0/blob/main/week15/演示视频_2分钟.mp4
- 若另传 B 站 / 网盘，可在此替换外部分享链接

## 三、已知限制

1. **本地小模型会幻觉**：`qwen2.5:0.5b` 在长课文与等级判断上可能编造细节；因此保留 RAG 开关做「有据可依 / 幻觉对照」，所有评分与等级结论均标注 **【需教师复核】**，不替代教师判断。
2. **语料范围有限**：`chroma_db/` 仅含《国际中文教育中文水平等级标准》(GF 0025—2021) 节选与《愚公移山》等课程公开材料，非全量教材；正式授课请以教材与官方标准为准。
3. **云端功能需本人密钥**：本地链路零密钥可完整演示；切换「云端优先」或启用 W14 看图写话实时出题需配置 `DEEPSEEK_API_KEY` / `DASHSCOPE_API_KEY`，未配置时自动兜底本地或样例题。
4. **隐私与红线**：所有演示作文与图片均为课程自编样例；真实学生录音、照片、作文必须先脱敏并取得授权，且不得入仓；`.env` 与真实密钥绝不提交。
5. **语音链路**：浏览器麦克风需 localhost 或 HTTPS；手机跨端演示需另配隧道，本版本以本机演示为主。

## 技术整合对照（≥3 项，实际整合 6 项）

| 技术 | 可验证痕迹 |
|---|---|
| RAG 学科知识库 | `week07_RAG/rag_qa.py`、`chroma_db/`、页面①「检索到的学科语料片段」 |
| 双引擎 + 多步规划 | `week06_双引擎/llm.py`、`week11_智能体/planner_agent.py`、页面①引擎单选与四步输出 |
| 工具调用 + MCP | `week09_工具调用/tool_agent.py`（白名单 AST）、`week10_MCP/hsk_mcp_server.py`、页面③ JSON 轨迹 |
| 低代码智能体 | `week12_低代码/system_prompt.md`、`week12_低代码/feedback_agent.py`、页面②三段式反馈 |
| 情绪形象 + 小游戏 | `week13_小游戏/subject_game.html`、`faces/`、页面②/④表情切换 |
| 多模态 + Streamlit 部署 | `week14_多模态/multimodal.py`、`week15_部署/app.py`、页面⑤与 `http://localhost:8501` |

## 提交前密钥复查（红线，必跑）

```bash
git status
git log --all -- .env
```

两行都应无 `.env` 命中；若历史曾误提交，须 `git filter-repo` 改历史或作废密钥重发，二者择一。详细自查记录见 `密钥红线自查.md`。

## 交付物索引

| # | 交付物 | 文件 |
|---|---|---|
| ① | Capstone v2.0 源码 | 本目录全部代码（已打 tag `v2.0`） |
| ② | README | `README.md`（本文件） |
| ③ | 2 分钟演示视频 | `演示视频_2分钟.mp4`（上方已附在线链接） |
| ④ | 项目报告 | `项目报告.md`（五段含 AI 使用披露） |
| ⑤ | 路演材料 | `路演材料.md`（3 分钟现场展示脚本） |
| ⑥ | 开源贡献记录 | `开源贡献记录.md` + `开源贡献证据/`（C1–C4 如实记录） |

预习验收材料：`交付物盘点表.md`、`密钥红线自查.md`、`预习验收/`、`作品集首页README_原根目录.md`。
