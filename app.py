import math
from datetime import date, datetime, timedelta

import requests
import streamlit as st

st.set_page_config(page_title="사주 풀이", page_icon="🐰", layout="centered")

# ───────── 사주 계산 (한국 표준시 기준) ─────────
STEM = [("갑", "甲", "wood"), ("을", "乙", "wood"), ("병", "丙", "fire"), ("정", "丁", "fire"),
        ("무", "戊", "earth"), ("기", "己", "earth"), ("경", "庚", "metal"), ("신", "辛", "metal"),
        ("임", "壬", "water"), ("계", "癸", "water")]
BRANCH = [("자", "子", "water"), ("축", "丑", "earth"), ("인", "寅", "wood"), ("묘", "卯", "wood"),
          ("진", "辰", "earth"), ("사", "巳", "fire"), ("오", "午", "fire"), ("미", "未", "earth"),
          ("신", "申", "metal"), ("유", "酉", "metal"), ("술", "戌", "earth"), ("해", "亥", "water")]
EL_KO = {"wood": "목", "fire": "화", "earth": "토", "metal": "금", "water": "수"}
EL_COLOR = {"wood": "#3f9a55", "fire": "#e0453f", "earth": "#c98f12", "metal": "#8791a6", "water": "#3b7fd6"}


def sun_longitude(jd: float) -> float:
    """태양 황경(도). 절기(입춘=315°) 판정에 사용."""
    t = (jd - 2451545) / 36525
    l0 = 280.46646 + 36000.76983 * t
    m = math.radians(357.52911 + 35999.05029 * t)
    c = (1.914602 - 0.004817 * t) * math.sin(m) + 0.019993 * math.sin(2 * m) + 0.000289 * math.sin(3 * m)
    om = math.radians(125.04 - 1934.136 * t)
    return (l0 + c - 0.00569 - 0.00478 * math.sin(om)) % 360


def calc_saju(d: date, hour: int, minute: int, has_time: bool):
    kst = datetime(d.year, d.month, d.day, hour if has_time else 12, minute if has_time else 0)
    utc = kst - timedelta(hours=9)
    jd = (utc - datetime(1970, 1, 1)).total_seconds() / 86400 + 2440587.5
    lon = sun_longitude(jd)

    sy = d.year - 1 if (d.month <= 2 and lon < 315) else d.year  # 연주: 입춘 기준
    ys, yb = (sy - 4) % 10, (sy - 4) % 12

    mi = int(((lon - 315) % 360) // 30)  # 월주: 절기 기준
    mb, ms = (2 + mi) % 12, ((ys % 5) * 2 + 2 + mi) % 10

    idx = (d.toordinal() + 1721425 - 2451545 + 54) % 60  # 일주: 2000-01-01 = 무오일
    ds, db = idx % 10, idx % 12

    hp = None
    if has_time:
        hb = ((hour * 60 + minute + 60) // 120) % 12
        hp = ((ds % 5) * 2 + hb) % 10, hb
    return {"연주": (ys, yb), "월주": (ms, mb), "일주": (ds, db), "시주": hp}


def name(p):
    return f"{STEM[p[0]][0]}{BRANCH[p[1]][0]}({STEM[p[0]][1]}{BRANCH[p[1]][1]})" if p else "모름"


# ───────── 화면 스타일 ─────────
st.markdown("""
<style>
.stApp{background:#fbd3dc}
h1,h2,h3{color:#e0527a !important}
.stButton>button{background:#e0527a;color:#fff;border:0;border-radius:999px;font-weight:700;padding:.6rem 1rem}
.stButton>button:hover{background:#c13a63;color:#fff}
.pillars{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:8px 0 16px}
.pillar{background:#fff1f4;border:1px solid #eba9ba;border-radius:14px;text-align:center;padding:14px 4px}
.pillar.me{border:2px solid #e0527a}
.pillar .t,.pillar .k{font-size:13px;color:#8a4f63}
.pillar .c{font-size:clamp(32px,9vw,50px);font-weight:700;line-height:1.15}
.bar{display:grid;grid-template-columns:40px 1fr 24px;align-items:center;gap:10px;font-size:14px;margin:4px 0}
.bar i{display:block;height:8px;border-radius:4px}
.head{display:flex;align-items:center;justify-content:space-between;gap:16px}
</style>
""", unsafe_allow_html=True)

BUNNY = """<svg width="110" viewBox="0 0 120 120" role="img" aria-label="토끼 캐릭터">
<g stroke="#eba9ba" stroke-width="3"><ellipse cx="42" cy="30" rx="12" ry="28" fill="#fff" transform="rotate(-8 42 30)"/>
<ellipse cx="78" cy="30" rx="12" ry="28" fill="#fff" transform="rotate(8 78 30)"/><ellipse cx="60" cy="80" rx="38" ry="32" fill="#fff"/></g>
<ellipse cx="42" cy="32" rx="5.5" ry="19" fill="#ffc6d3" transform="rotate(-8 42 32)"/>
<ellipse cx="78" cy="32" rx="5.5" ry="19" fill="#ffc6d3" transform="rotate(8 78 32)"/>
<ellipse cx="35" cy="90" rx="7" ry="4.5" fill="#ffb3c6" opacity=".85"/><ellipse cx="85" cy="90" rx="7" ry="4.5" fill="#ffb3c6" opacity=".85"/>
<circle cx="46" cy="78" r="4.5" fill="#4a2a35"/><circle cx="74" cy="78" r="4.5" fill="#4a2a35"/>
<circle cx="47.6" cy="76.4" r="1.5" fill="#fff"/><circle cx="75.6" cy="76.4" r="1.5" fill="#fff"/>
<ellipse cx="60" cy="86" rx="3.5" ry="2.5" fill="#ff8fab"/>
<path d="M60 88.5v3M60 91.5q-5 5-9 1M60 91.5q5 5 9 1" stroke="#4a2a35" stroke-width="2" fill="none" stroke-linecap="round"/></svg>"""

st.markdown(f'<div class="head"><div><h1 style="margin:0">사주 풀이</h1>'
            f'<p style="margin:4px 0 0;color:#8a4f63">생년월일과 태어난 시간을 입력하면 토끼가 AI로 풀이해 드려요.</p></div>{BUNNY}</div>',
            unsafe_allow_html=True)

# ───────── 입력 ─────────
with st.form("saju"):
    birth = st.date_input("생년월일 (양력)", value=date(2000, 1, 1),
                          min_value=date(1900, 1, 1), max_value=date(2100, 12, 31))
    unknown = st.checkbox("태어난 시간을 몰라요")
    c1, c2 = st.columns(2)
    hour = c1.selectbox("시", range(24), index=12,
                        format_func=lambda h: f"{'오전' if h < 12 else '오후'} {h % 12 or 12}시", disabled=False)
    minute = c2.selectbox("분", range(60), format_func=lambda n: f"{n}분")
    c3, c4 = st.columns(2)
    gender = c3.selectbox("성별", ["선택 안 함", "여성", "남성"])
    model = c4.text_input("Groq 모델", value="openai/gpt-oss-120b")
    api_key = st.text_input("내 Groq API 키", type="password", placeholder="gsk_...",
                            help="console.groq.com/keys 에서 무료로 발급할 수 있어요. 키는 저장되지 않아요.")
    go = st.form_submit_button("사주 보기", use_container_width=True)

# ───────── 결과 ─────────
if go:
    if not api_key.strip():
        st.error("Groq API 키를 입력해 주세요.")
        st.stop()

    s = calc_saju(birth, hour, minute, not unknown)
    cells = ""
    for label in ["시주", "일주", "월주", "연주"]:
        p = s[label]
        if p is None:
            cells += f'<div class="pillar"><div class="t">{label}</div><div class="c" style="color:#8a4f63">?</div><div class="k">모름</div></div>'
            continue
        (sk, sh, se), (bk, bh, be) = STEM[p[0]], BRANCH[p[1]]
        me = " me" if label == "일주" else ""
        cells += (f'<div class="pillar{me}"><div class="t">{label}</div>'
                  f'<div class="c" style="color:{EL_COLOR[se]}">{sh}</div><div class="k">{sk}{EL_KO[se]}</div>'
                  f'<div class="c" style="color:{EL_COLOR[be]}">{bh}</div><div class="k">{bk}{EL_KO[be]}</div></div>')
    st.markdown(f'<div class="pillars">{cells}</div>', unsafe_allow_html=True)

    cnt = {k: 0 for k in EL_KO}
    for p in s.values():
        if p:
            cnt[STEM[p[0]][2]] += 1
            cnt[BRANCH[p[1]][2]] += 1
    mx = max(max(cnt.values()), 1)
    bars = "".join(
        f'<div class="bar"><span style="color:{EL_COLOR[k]}">{EL_KO[k]}</span>'
        f'<i style="width:{max(cnt[k] / mx * 100, 2)}%;background:{EL_COLOR[k]};opacity:{1 if cnt[k] else .25}"></i>'
        f'<span>{cnt[k]}</span></div>' for k in cnt)
    st.markdown(bars, unsafe_allow_html=True)

    dm = STEM[s["일주"][0]]
    user = (f"아래 사주 원국을 풀이해 주세요.\n- 연주: {name(s['연주'])}\n- 월주: {name(s['월주'])}\n"
            f"- 일주: {name(s['일주'])}\n- 시주: {name(s['시주'])}\n- 일간(나): {dm[0]}({dm[1]}) {EL_KO[dm[2]]}\n"
            f"- 오행 분포(천간+지지 8글자): " + " ".join(f"{EL_KO[k]}{v}" for k, v in cnt.items()) +
            f"\n- 성별: {'밝히지 않음' if gender == '선택 안 함' else gender}\n- 올해: {date.today().year}년")
    system = ("당신은 따뜻하고 차분한 말투의 명리학 상담가입니다. 사용자가 준 사주 여덟 글자와 오행 분포는 이미 정확히 "
              "계산된 값이니 다시 계산하거나 바꾸지 말고 그대로 풀이하세요. 일간을 중심으로 해석하고, 시주가 '모름'이면 "
              "시주 해석은 생략하세요. 한국어로, 아래 소제목(## 형식)에 맞춰 각 2~4문장으로 쓰세요: ## 타고난 기질 / "
              "## 오행의 균형 / ## 관계와 사랑 / ## 일과 진로 / ## 올해의 흐름 / ## 한 줄 조언. 단정적인 예언(죽음, 질병, "
              "재난 등)은 하지 말고, 참고용 풀이라는 태도를 유지하세요.")
    body = {"model": model.strip(), "temperature": 0.8, "max_completion_tokens": 4000,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"

    with st.spinner("토끼가 사주를 풀이하는 중이에요…"):
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {api_key.strip()}"}, json=body, timeout=90)
        except requests.RequestException:
            st.error("Groq에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
            st.stop()
    if r.status_code == 401:
        st.error("API 키가 올바르지 않아요. gsk_로 시작하는 키를 다시 확인해 주세요.")
    elif r.status_code == 404:
        st.error("이 모델은 내 계정에서 쓸 수 없어요. 모델 칸을 openai/gpt-oss-120b로 바꿔 보세요.")
    elif r.status_code == 429:
        st.error("요청이 너무 많아요. 잠시 후 다시 시도해 주세요.")
    elif not r.ok:
        st.error(f"Groq 오류 ({r.status_code}): {r.text[:200]}")
    else:
        st.markdown(r.json()["choices"][0]["message"]["content"])
        st.caption("재미와 참고용 풀이예요. 중요한 결정은 스스로, 또는 믿을 수 있는 사람과 상의해서 내려 주세요.")
