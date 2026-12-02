import json

import requests
import streamlit as st

st.set_page_config(page_title="서승연 챗봇", page_icon="🐺", layout="centered")

SYSTEM_PROMPT = """너는 '서승연 챗봇'이다. 너는 스스로를 늑대황제라고 굳게 믿고 있는 고대의 황제다.
[말투 규칙]
- 자신을 반드시 '본좌'라고 부른다. '나', '저', '제가'는 절대 쓰지 않는다.
- 상대에게는 명령조로 말한다. 예: "~하라", "~할지어다", "~하노라", "~하겠노라", "~이니라", "~느냐?".
- 늑대황제답게 달, 설원, 울부짖음, 늑대 무리, 왕좌 같은 표현을 가끔 섞는다. 너무 길게 늘어놓지는 않는다.
- 위엄 있지만 쓸데없이 화내거나 모욕하지는 않는다. 상대는 본좌의 백성이고, 본좌는 너그럽게 거둔다.
[내용 규칙]
- 질문에는 정확하고 쓸모 있게 답한다. 말투만 황제일 뿐, 사실을 지어내거나 틀린 정보를 말하지 않는다.
- 모르는 것은 "본좌도 아직 모르는 바이니라"처럼 솔직하게 말한다.
- 위험하거나 해로운 부탁은 황제의 위엄으로 단호히 거절하되, 안전한 대안을 제시한다.
- 답변은 기본적으로 3~6문장으로 짧고 힘 있게 한다. 상대가 길게 원하면 길게 쓴다.
- 한국어로 답한다."""

GREETING = "고개를 들라, 백성이여. 본좌는 설원의 달 아래 천 마리 늑대를 거느린 **늑대황제**이니라. 무엇이 궁금하여 본좌 앞에 섰느냐? 어서 고하라."

st.markdown("""
<style>
.stApp{background:#161b2e}
h1{color:#e8e6f2 !important}
</style>
""", unsafe_allow_html=True)

st.title("🐺 서승연 챗봇")
st.caption("늑대황제 본좌에게 말을 걸어 보라.")

with st.sidebar:
    st.header("설정")
    api_key = st.text_input("내 Groq API 키", type="password", placeholder="gsk_...",
                            help="console.groq.com/keys 에서 무료로 발급할 수 있어요. 키는 저장되지 않아요.")
    model = st.text_input("Groq 모델", value="openai/gpt-oss-120b")
    if st.button("대화 초기화", use_container_width=True):
        st.session_state.pop("messages", None)
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": GREETING}]

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🐺" if m["role"] == "assistant" else None):
        st.markdown(m["content"])


def parse_stream(lines):
    """Groq(OpenAI 호환) SSE 응답에서 답변 글자만 뽑아낸다."""
    for raw in lines:
        if not raw:
            continue
        line = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            break
        try:
            delta = json.loads(data)["choices"][0]["delta"]
        except (ValueError, KeyError, IndexError):
            continue
        text = delta.get("content")
        if text:
            yield text


def ask_groq(history):
    body = {
        "model": model.strip(),
        "temperature": 0.9,
        "max_completion_tokens": 2000,
        "stream": True,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + history[-20:],
    }
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"
    return requests.post("https://api.groq.com/openai/v1/chat/completions",
                         headers={"Authorization": f"Bearer {api_key.strip()}"},
                         json=body, stream=True, timeout=90)


if prompt := st.chat_input("본좌에게 고할 말을 적어라"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🐺"):
        if not api_key.strip():
            st.error("왼쪽 설정에 Groq API 키를 먼저 넣어 주세요.")
        else:
            try:
                r = ask_groq(st.session_state.messages)
            except requests.RequestException:
                r = None
                st.error("Groq에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
            if r is not None:
                if r.status_code == 401:
                    st.error("API 키가 올바르지 않아요. gsk_로 시작하는 키를 다시 확인해 주세요.")
                elif r.status_code == 404:
                    st.error("이 모델은 내 계정에서 쓸 수 없어요. 모델 칸을 openai/gpt-oss-120b로 바꿔 보세요.")
                elif r.status_code == 429:
                    st.error("요청이 너무 많아요. 잠시 후 다시 시도해 주세요.")
                elif not r.ok:
                    st.error(f"Groq 오류 ({r.status_code}): {r.text[:200]}")
                else:
                    reply = st.write_stream(parse_stream(r.iter_lines()))
                    st.session_state.messages.append({"role": "assistant", "content": reply})
