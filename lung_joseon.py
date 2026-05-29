import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="폐질환 진찰 시스템", page_icon="🫁", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&family=Nanum+Gothic:wght@400;700&display=swap');

* { box-sizing: border-box; }

/* ── 커서 ── */
.joseon-cursor-dot {
    position: fixed; width: 10px; height: 10px;
    background: #6B1A1A; border-radius: 50%;
    pointer-events: none; z-index: 2147483647;
    box-shadow: 0 0 8px rgba(107,26,26,0.6);
    top: 0; left: 0;
    transition: transform 0.06s, background 0.2s;
}
.joseon-cursor-ring {
    position: fixed; width: 38px; height: 38px;
    border: 1.5px solid rgba(107,26,26,0.45);
    border-radius: 50%; pointer-events: none; z-index: 2147483646;
    top: 0; left: 0;
    transition: transform 0.15s, border-color 0.2s;
}
.joseon-ink-canvas {
    position: fixed; top: 0; left: 0;
    width: 100vw; height: 100vh;
    z-index: 0; pointer-events: none;
}

/* ── 전체 배경 (한지) ── */
.stApp {
    background-color: #F5ECD7 !important;
    background-image:
        url("data:image/svg+xml,%3Csvg width='300' height='300' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)' opacity='0.07'/%3E%3C/svg%3E") !important;
}

/* ── 사이드바 ── */
[data-testid="stSidebar"] {
    background: #2A1408 !important;
    border-right: 3px solid #8B2020 !important;
}
[data-testid="stSidebar"] * {
    font-family: 'Nanum Myeongjo', serif !important;
    color: #F5ECD7 !important;
}

/* ── 타이틀 박스 ── */
.joseon-title-wrap {
    text-align: center;
    padding: 1.5rem 1rem 1rem;
    border-bottom: 2px solid #8B2020;
    margin-bottom: 1.5rem;
    position: relative;
}
.joseon-title-wrap::before,
.joseon-title-wrap::after {
    content: '◈';
    color: #B8860B;
    font-size: 1.1rem;
    position: absolute;
    top: 50%; transform: translateY(-50%);
}
.joseon-title-wrap::before { left: 1rem; }
.joseon-title-wrap::after  { right: 1rem; }

.joseon-main-title {
    font-family: 'Nanum Myeongjo', serif;
    font-size: 2.8rem; font-weight: 800;
    color: #2A1408;
    letter-spacing: 0.35em;
    text-shadow: 2px 2px 0px rgba(107,26,26,0.15);
    margin: 0;
}
.joseon-sub-title {
    font-family: 'Nanum Myeongjo', serif;
    font-size: 0.95rem; color: #6B1A1A;
    letter-spacing: 0.25em; margin-top: 0.3rem;
}
.joseon-deco-line {
    display: flex; align-items: center;
    gap: 0.5rem; justify-content: center;
    margin: 0.6rem 0 0;
    color: #B8860B; font-size: 0.85rem; letter-spacing: 0.3em;
}

/* ── 섹션 뱃지 ── */
.section-badge {
    font-family: 'Nanum Myeongjo', serif;
    font-size: 1.05rem; font-weight: 700;
    color: #2A1408; letter-spacing: 0.2em;
    border-left: 4px solid #8B2020;
    padding: 0.3rem 0.8rem;
    background: rgba(139,32,32,0.06);
    margin: 1rem 0 0.8rem;
    display: inline-block;
}

/* ── 슬라이더 ── */
div[data-testid="stSlider"] label p {
    font-family: 'Nanum Myeongjo', serif !important;
    color: #2A1408 !important; font-size: 0.95rem !important;
    font-weight: 700 !important; letter-spacing: 0.1em !important;
}
div[data-testid="stSlider"] div[data-baseweb="slider"] div[role="slider"] {
    background: #8B2020 !important;
    box-shadow: 0 0 0 3px rgba(139,32,32,0.2) !important;
    border: 2px solid #6B1A1A !important;
    width: 18px !important; height: 18px !important;
}
div[data-testid="stSlider"] div[data-baseweb="slider"] > div:first-child {
    background: rgba(42,20,8,0.15) !important; height: 3px !important;
}
div[data-testid="stSlider"] div[data-baseweb="slider"] > div:first-child > div:first-child {
    background: linear-gradient(90deg, #8B2020, #B8860B) !important; height: 3px !important;
}

/* ── 버튼 ── */
div[data-testid="stButton"] > button {
    font-family: 'Nanum Myeongjo', serif !important;
    font-weight: 700 !important; font-size: 1rem !important;
    letter-spacing: 0.3em !important; color: #F5ECD7 !important;
    background: #6B1A1A !important;
    border: 1.5px solid #8B2020 !important; border-radius: 2px !important;
    padding: 0.75rem 0 !important; width: 100% !important;
    box-shadow: 3px 3px 0px #2A1408, 0 0 20px rgba(107,26,26,0.2) !important;
    animation: inkPulse 3s ease-in-out infinite !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stButton"] > button:hover {
    background: #8B2020 !important;
    box-shadow: 5px 5px 0px #2A1408, 0 0 30px rgba(139,32,32,0.3) !important;
    transform: translate(-1px, -1px) !important;
}
@keyframes inkPulse {
    0%,100% { box-shadow: 3px 3px 0px #2A1408, 0 0 20px rgba(107,26,26,0.2); }
    50%      { box-shadow: 3px 3px 0px #2A1408, 0 0 32px rgba(107,26,26,0.4); }
}

/* ── 컨테이너 카드 ── */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(245,236,215,0.85) !important;
    border: 1.5px solid rgba(139,32,32,0.35) !important;
    border-radius: 2px !important;
    box-shadow: 4px 4px 0px rgba(42,20,8,0.12) !important;
}

/* ── 메트릭 ── */
div[data-testid="stMetric"] {
    background: rgba(139,32,32,0.06) !important;
    border: 1.5px solid rgba(139,32,32,0.25) !important;
    border-radius: 2px !important; padding: 1rem 1.2rem !important;
    box-shadow: 3px 3px 0 rgba(42,20,8,0.08) !important;
}
div[data-testid="stMetricValue"] > div {
    font-family: 'Nanum Myeongjo', serif !important;
    color: #6B1A1A !important; font-size: 2rem !important;
    font-weight: 800 !important;
}
div[data-testid="stMetricLabel"] > div > p {
    font-family: 'Nanum Myeongjo', serif !important;
    color: #2A1408 !important; letter-spacing: 0.15em !important;
    font-weight: 700 !important;
}

/* ── 결과 카드 ── */
.result-card {
    padding: 1.5rem 2rem;
    border-radius: 2px;
    border: 2px solid;
    box-shadow: 5px 5px 0px rgba(42,20,8,0.15);
    margin-bottom: 1.2rem;
    font-family: 'Nanum Myeongjo', serif;
    position: relative;
}
.result-card::before {
    content: '判';
    position: absolute; top: 0.6rem; right: 1rem;
    font-size: 2.5rem; opacity: 0.08; font-weight: 800;
}

/* ── 구분선 ── */
.joseon-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #8B2020, #B8860B, #8B2020, transparent);
    margin: 1.2rem 0; border: none;
}

/* ── 스크롤바 ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #F5ECD7; }
::-webkit-scrollbar-thumb { background: #8B2020; border-radius: 3px; }

#MainMenu, footer { visibility: hidden; }
</style>

<script>
(function boot() {
    if (document.querySelector('.joseon-cursor-dot')) return;

    /* 커서 dot */
    const dot = document.createElement('div');
    dot.className = 'joseon-cursor-dot';
    document.body.appendChild(dot);

    /* 커서 ring */
    const ring = document.createElement('div');
    ring.className = 'joseon-cursor-ring';
    document.body.appendChild(ring);

    /* 먹물 파티클 캔버스 */
    const canvas = document.createElement('canvas');
    canvas.className = 'joseon-ink-canvas';
    document.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');

    let mx = innerWidth/2, my = innerHeight/2;
    let rx = mx, ry = my;
    let W, H;

    document.addEventListener('mousemove', e => {
        mx = e.clientX; my = e.clientY;
        dot.style.transform = `translate(${mx-5}px,${my-5}px)`;
    });
    (function lag() {
        rx += (mx - rx - 19) * 0.11;
        ry += (my - ry - 19) * 0.11;
        ring.style.transform = `translate(${rx}px,${ry}px)`;
        requestAnimationFrame(lag);
    })();

    document.addEventListener('mousedown', () => {
        dot.style.background  = '#B8860B';
        dot.style.boxShadow   = '0 0 14px rgba(184,134,11,0.7)';
        dot.style.transform   = `translate(${mx-5}px,${my-5}px) scale(2.2)`;
        ring.style.borderColor = 'rgba(184,134,11,0.6)';
        ring.style.transform   = `translate(${rx}px,${ry}px) scale(0.5)`;
        /* 클릭 시 먹물 번짐 */
        spawnInkBlob(mx, my);
    });
    document.addEventListener('mouseup', () => {
        dot.style.background  = '#6B1A1A';
        dot.style.boxShadow   = '0 0 8px rgba(107,26,26,0.6)';
        dot.style.transform   = `translate(${mx-5}px,${my-5}px) scale(1)`;
        ring.style.borderColor = 'rgba(107,26,26,0.45)';
        ring.style.transform   = `translate(${rx}px,${ry}px) scale(1)`;
    });

    function resize() { W = canvas.width = innerWidth; H = canvas.height = innerHeight; }
    resize(); addEventListener('resize', resize);

    /* ── 파티클 (먹물 방울) ── */
    const drops = [];
    const inkBlobs = [];

    for (let i = 0; i < 55; i++) drops.push(mkDrop());

    function mkDrop() {
        return {
            x: Math.random()*(W||1200), y: Math.random()*(H||800),
            vx: (Math.random()-0.5)*0.25, vy: Math.random()*0.18+0.05,
            r: Math.random()*2.2+0.5, a: Math.random()*0.22+0.06,
            rot: Math.random()*Math.PI*2
        };
    }

    function spawnInkBlob(x, y) {
        inkBlobs.push({ x, y, r: 2, maxR: 60+Math.random()*40, a: 0.28, done: false });
    }

    /* 커서 주변 파티클 끌림 */
    function drawLines() {
        for (const p of drops) {
            const d = Math.hypot(p.x-mx, p.y-my);
            if (d < 180) {
                ctx.beginPath(); ctx.moveTo(p.x,p.y); ctx.lineTo(mx,my);
                ctx.strokeStyle = `rgba(107,26,26,${0.18*(1-d/180)})`;
                ctx.lineWidth = 0.6; ctx.stroke();
            }
        }
    }

    (function loop() {
        ctx.clearRect(0, 0, W, H);

        /* 먹물 번짐 애니메이션 */
        for (const b of inkBlobs) {
            if (b.done) continue;
            b.r += (b.maxR - b.r) * 0.07;
            b.a *= 0.94;
            if (b.a < 0.003) { b.done = true; continue; }
            const g = ctx.createRadialGradient(b.x,b.y,0,b.x,b.y,b.r);
            g.addColorStop(0, `rgba(107,26,26,${b.a})`);
            g.addColorStop(0.5, `rgba(42,20,8,${b.a*0.5})`);
            g.addColorStop(1, `rgba(42,20,8,0)`);
            ctx.beginPath(); ctx.arc(b.x,b.y,b.r,0,Math.PI*2);
            ctx.fillStyle = g; ctx.fill();
        }

        /* 먹물 방울 */
        for (let i = 0; i < drops.length; i++) {
            const p = drops[i];
            p.x += p.vx; p.y += p.vy; p.rot += 0.01;
            if (p.y > H+10) Object.assign(drops[i], mkDrop(), { y: -10 });

            /* 타원형 먹물 방울 */
            ctx.save();
            ctx.translate(p.x, p.y); ctx.rotate(p.rot);
            ctx.beginPath();
            ctx.ellipse(0, 0, p.r*0.7, p.r, 0, 0, Math.PI*2);
            ctx.fillStyle = `rgba(42,20,8,${p.a})`;
            ctx.fill();
            ctx.restore();
        }

        drawLines();
        requestAnimationFrame(loop);
    })();
})();
</script>
""", unsafe_allow_html=True)

# ── 에셋 로드 ────────────────────────────────────────────────────────
@st.cache_resource
def load_assets():
    model  = joblib.load("cancer.pkl")
    scaler = joblib.load("cancerscaler.pkl")
    df     = pd.read_csv("cancerdata.csv")
    return model, scaler, df

try:
    model, scaler, df = load_assets()
except Exception as e:
    st.error(f"에러: {e}")
    st.stop()

# ── 타이틀 ──────────────────────────────────────────────────────────
st.markdown("""
<div class="joseon-title-wrap">
    <div class="joseon-main-title">🫁 肺疾患 診察 시스템</div>
    <div class="joseon-sub-title">인공지능 기반 폐암 고위험군 군집 분석</div>
    <div class="joseon-deco-line">── ◈ ── ◈ ── ◈ ──</div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("## 🫁 肺疾患 診察")
st.sidebar.markdown("---")
st.sidebar.markdown("군집 분석 기반 폐암 위험도 판별 시스템\n\n본 시스템은 AI 보조 진단 도구로,\n의학적 진단을 대체하지 않습니다.")

# ── 레이아웃 ─────────────────────────────────────────────────────────
col_input, col_result = st.columns([1, 2], gap="large")

with col_input:
    st.markdown('<div class="section-badge">📋 환자 정보 입력</div>', unsafe_allow_html=True)
    with st.container(border=True):
        age   = st.slider("나이 (세)",         1,   100,  35)
        smoke = st.slider("흡연량 (개비/일)",  0.0, 60.0, 10.0, 1.0)
        drink = st.slider("음주량 (잔/주)",    0.0, 40.0,  2.0, 1.0)
        st.write("")
        analyze_btn = st.button("⚖ 진 찰 실 행", use_container_width=True)

with col_result:
    if analyze_btn:
        new_pt        = pd.DataFrame([[age, smoke, drink]], columns=['나이','흡연량','음주량'])
        new_pt_scaled = scaler.transform(new_pt)
        pred_cluster  = model.predict(new_pt_scaled)[0]

        cluster_meta = {
            0: {"bg":"#EEF5EA","border":"#5A8A3C","icon":"✅","label":"매우 건강군 (一品 건강)",   "risk":10,  "desc":"현재 생활 습관을 유지하소서."},
            1: {"bg":"#FDF6E3","border":"#B8860B","icon":"⚠️","label":"건강 주의군 (二品 주의)",   "risk":40,  "desc":"생활 습관 개선이 필요하옵니다."},
            2: {"bg":"#FDF0E8","border":"#C0622A","icon":"🚨","label":"위험군 (三品 위험)",        "risk":70,  "desc":"즉각적인 진찰을 권고드리옵니다."},
            3: {"bg":"#FDE8E8","border":"#8B2020","icon":"☢️","label":"고위험군 (四品 집중 관리)", "risk":95,  "desc":"즉시 의관을 찾으시옵소서."},
        }
        meta = cluster_meta.get(pred_cluster, cluster_meta[0])

        # 결과 카드
        st.markdown(f"""
        <div class="result-card" style="background:{meta['bg']};border-color:{meta['border']};">
            <h2 style="margin:0;font-family:'Nanum Myeongjo',serif;color:#2A1408;letter-spacing:0.15em;">
                {meta['icon']} {meta['label']}
            </h2>
            <p style="font-family:'Nanum Myeongjo',serif;color:#4A2A18;margin:0.6rem 0 0;font-size:1rem;letter-spacing:0.05em;">
                {meta['desc']}<br>
                <span style="color:#6B1A1A;font-weight:700;">군집 {pred_cluster}번</span>으로 판정되었사옵니다.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f'<div class="section-badge">⚖ 위험도 판정 : {meta["risk"]}%</div>', unsafe_allow_html=True)
        st.progress(meta["risk"] / 100)

        st.markdown('<hr class="joseon-divider">', unsafe_allow_html=True)
        st.markdown('<div class="section-badge">📍 환자 분포 위치</div>', unsafe_allow_html=True)

        # Plotly 차트 (조선 느낌 색상)
        fig = px.scatter(
            df, x='나이', y='흡연량', color='cluster',
            color_continuous_scale=[[0,'#5A8A3C'],[0.33,'#B8860B'],[0.66,'#C0622A'],[1,'#8B2020']],
            opacity=0.45,
            labels={'cluster':'군집'},
            title="군집별 환자 분포 (나이 vs 흡연량)"
        )
        fig.add_trace(go.Scatter(
            x=[age], y=[smoke], mode='markers',
            marker=dict(color='#2A1408', size=18, symbol='x',
                        line=dict(width=2.5, color='#B8860B')),
            name='현재 환자'
        ))
        fig.update_layout(
            plot_bgcolor='#FAF3E0',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Nanum Myeongjo, serif', color='#2A1408'),
            title_font=dict(family='Nanum Myeongjo, serif', size=15, color='#2A1408'),
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        fig.update_xaxes(gridcolor='rgba(42,20,8,0.1)', linecolor='rgba(42,20,8,0.3)')
        fig.update_yaxes(gridcolor='rgba(42,20,8,0.1)', linecolor='rgba(42,20,8,0.3)')

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.markdown("""
        <div style="
            text-align:center; padding:3rem 2rem;
            border:1.5px dashed rgba(139,32,32,0.3);
            border-radius:2px; margin-top:1rem;
            background:rgba(245,236,215,0.5);
        ">
            <div style="font-size:3rem; margin-bottom:1rem;">🫁</div>
            <div style="font-family:'Nanum Myeongjo',serif;font-size:1.1rem;
                        color:#6B1A1A;letter-spacing:0.2em;font-weight:700;">
                환자 정보를 입력하시고<br>진찰을 실행하소서
            </div>
            <div style="font-family:'Nanum Myeongjo',serif;font-size:0.8rem;
                        color:rgba(107,26,26,0.5);letter-spacing:0.15em;margin-top:0.8rem;">
                ── ◈ 肺疾患 判別 系 ◈ ──
            </div>
        </div>
        """, unsafe_allow_html=True)
