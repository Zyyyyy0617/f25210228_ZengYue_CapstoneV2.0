# W14 多模态接入：图像理解 + 语音合成/转写（单密钥版）
# 依赖：pip install openai requests python-dotenv（复用 W4/W6）
# 2026-12-21 实测：一把 DASHSCOPE_API_KEY 覆盖图像 + TTS + ASR 三条链路；
#   模型 qwen-vl-plus 已下线(404)，视觉改用现役 qwen3-vl-plus。
import os
import sys
import base64

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402  数据路径 + 加载 .env

weekpath.load_env()

import openai  # noqa: E402
import requests  # noqa: E402

_vl = None
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
API_ROOT = "https://dashscope.aliyuncs.com/api/v1/services"


def _key():
    key = os.getenv("DASHSCOPE_API_KEY")
    if not key:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY，多模态功能不可用")
    return key


def vl_client():
    """通义视觉模型（兼容 OpenAI 接口）——按需创建，缺密钥时给出可操作的报错。"""
    global _vl
    if _vl is None:
        _vl = openai.OpenAI(base_url=BASE_URL, api_key=_key())
    return _vl


def image_to_exercise(image_path):
    """看图生成'看图写话'练习题。"""
    with open(image_path, "rb") as f:
        img = base64.b64encode(f.read()).decode()
    r = vl_client().chat.completions.create(
        model="qwen3-vl-plus",  # 2026 现役视觉模型；旧 qwen-vl-plus 已下线
        messages=[{"role": "user", "content": [
            {"type": "text", "text": "基于这张图出一道国际中文'看图写话'练习题，并附 3 条评分要点。"},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,%s" % img}},
        ]}],
    )
    return r.choices[0].message.content


def text_to_speech(text, out_path, voice="longanhuan_v3.1"):
    """平台原生 TTS：把自编朗读文本合成 wav（OpenAI 兼容端点无音频接口）。"""
    r = requests.post(
        API_ROOT + "/audio/tts/SpeechSynthesizer",
        headers={"Authorization": "Bearer " + _key()},
        json={"model": "qwen-audio-3.1-tts-flash",
              "input": {"text": text, "voice": voice, "format": "wav", "sample_rate": 24000}},
        timeout=90,
    )
    r.raise_for_status()
    audio_url = r.json()["output"]["audio"]["url"]
    ar = requests.get(audio_url, timeout=90)
    ar.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(ar.content)
    return out_path


def speech_to_text(audio_path):
    """平台原生 ASR：本地音频 base64 Data URI 直传，无需 OpenAI 密钥。"""
    with open(audio_path, "rb") as f:
        ext = os.path.splitext(audio_path)[1].lower().lstrip(".")
        mime = "audio/mp3" if ext == "mp3" else "audio/wav"
        uri = "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode())
    r = requests.post(
        API_ROOT + "/aigc/multimodal-generation/generation",
        headers={"Authorization": "Bearer " + _key(), "Content-Type": "application/json",
                 "X-DashScope-SSE": "disable"},
        json={"model": "fun-asr-flash-2026-06-15",
              "input": {"messages": [{"role": "user", "content": [
                  {"type": "input_audio", "input_audio": {"data": uri}}]}]},
              "parameters": {"format": ext, "sample_rate": 24000}},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["output"]["text"]


def _find_audio():
    """优先本人录音 mp3；没有则用课堂合成的 wav 走通链路。"""
    for name in ("student_speech.mp3", "student_speech.wav"):
        p = weekpath.data_path(name)
        if os.path.exists(p):
            return p
    return None


if __name__ == "__main__":
    pic = weekpath.data_path("pic1.jpg")
    audio = _find_audio()

    if os.path.exists(pic):
        print("【看图写话】\n", image_to_exercise(pic))
    else:
        print("跳过图像：未找到 data/pic1.jpg（自行放入一张教学图片即可）")

    if audio:
        text = speech_to_text(audio)
        print("【音频来源】", os.path.basename(audio))
        print("【转写文本】\n", text)
        from llm import LLM
        print("【口语点评】\n", LLM().ask("请按口语流利度框架点评这段转写文本：\n" + text, prefer="api"))
    else:
        print("跳过语音：未找到 data/student_speech.mp3 或 .wav")

# 隐私纪律：放入真实学生作文/录音/照片前必须脱敏并取得授权；
# data/private/ 已在 .gitignore 中排除，绝不提交进公开仓库。
