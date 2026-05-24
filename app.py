from pathlib import Path
import streamlit as st
import plotly.express as px
import pandas as pd
import helper
import settings

st.set_page_config(
    page_title="EcoVision — Waste Detection",
    page_icon="♻️",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0d0f12; }

section[data-testid="stSidebar"] {
    background: #111418 !important;
    border-right: 1px solid #1e2228;
}
section[data-testid="stSidebar"] * { color: #c8d0dc !important; }

.sidebar-brand {
    display: flex; align-items: center; gap: 10px;
    padding: 1.4rem 0 2rem;
    border-bottom: 1px solid #1e2228; margin-bottom: 1.5rem;
}
.sidebar-brand .icon { font-size: 28px; line-height: 1; }
.sidebar-brand .name {
    font-family: 'Syne', sans-serif; font-weight: 700;
    font-size: 20px; color: #e8edf2 !important; letter-spacing: -0.3px;
}
.sidebar-brand .version {
    font-size: 11px; color: #4ade80 !important;
    letter-spacing: 0.8px; font-weight: 500;
}

.info-card {
    background: #181c22; border: 1px solid #1e2228;
    border-radius: 10px; padding: 14px 16px; margin-bottom: 10px;
}
.info-card .label {
    font-size: 10px; letter-spacing: 1.2px; text-transform: uppercase;
    color: #556070 !important; font-weight: 500; margin-bottom: 4px;
}
.info-card .value { font-size: 14px; font-weight: 500; color: #c8d0dc !important; }

.hero { padding: 3rem 0 1.8rem; max-width: 680px; }
.hero .tag {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(74,222,128,0.1); border: 1px solid rgba(74,222,128,0.25);
    color: #4ade80; font-size: 11px; font-weight: 500;
    letter-spacing: 1px; text-transform: uppercase;
    padding: 5px 12px; border-radius: 100px; margin-bottom: 20px;
}
.hero h1 {
    font-family: 'Syne', sans-serif; font-size: 46px; font-weight: 800;
    line-height: 1.08; letter-spacing: -1.5px; color: #e8edf2; margin: 0 0 14px;
}
.hero h1 span { color: #4ade80; }
.hero p {
    font-size: 15px; line-height: 1.7; color: #7a8694;
    font-weight: 300; margin: 0; max-width: 520px;
}

.badges-row { display: flex; gap: 10px; flex-wrap: wrap; margin: 1.8rem 0 2.2rem; }
.badge {
    display: flex; align-items: center; gap: 8px;
    padding: 7px 15px; border-radius: 100px;
    font-size: 13px; font-weight: 500;
}
.badge-recyclable    { background: rgba(233,192,78,0.10); border: 1px solid rgba(233,192,78,0.28); color: #E9C04E; }
.badge-nonrecyclable { background: rgba(94,128,173,0.10); border: 1px solid rgba(94,128,173,0.28); color: #8ab0d8; }
.badge-hazardous     { background: rgba(194,84,85,0.10);  border: 1px solid rgba(194,84,85,0.28);  color: #e07879; }
.badge-dot { width: 7px; height: 7px; border-radius: 50%; }
.dot-y { background: #E9C04E; }
.dot-b { background: #8ab0d8; }
.dot-r { background: #e07879; }

.detection-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 16px;
}
.detection-title {
    font-family: 'Syne', sans-serif; font-size: 16px;
    font-weight: 600; color: #c8d0dc; letter-spacing: -0.3px;
}
.live-dot {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11px; letter-spacing: 0.8px; text-transform: uppercase;
    color: #4ade80; font-weight: 500;
}
.live-dot::before {
    content: ''; width: 6px; height: 6px; border-radius: 50%;
    background: #4ade80; animation: pulse 1.8s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.4; transform: scale(0.7); }
}

.sec-header {
    font-family: 'Syne', sans-serif; font-size: 15px; font-weight: 700;
    color: #c8d0dc; letter-spacing: -0.3px;
    border-left: 3px solid #4ade80; padding-left: 12px;
    margin: 2.2rem 0 1rem;
}

.kpi-card {
    background: #111418; border: 1px solid #1e2228;
    border-radius: 14px; padding: 18px 20px; margin-bottom: 4px;
}
.kpi-label {
    font-size: 10px; letter-spacing: 1.2px; text-transform: uppercase;
    color: #3a4452; font-weight: 500; margin-bottom: 7px;
}
.kpi-value {
    font-family: 'Syne', sans-serif; font-size: 28px; font-weight: 800;
    color: #e8edf2; letter-spacing: -0.8px; line-height: 1;
}
.kpi-value span { font-size: 13px; color: #4ade80; margin-left: 3px; font-weight: 500; }

.stRecyclable {
    background: rgba(233,192,78,0.08); border: 1px solid rgba(233,192,78,0.22);
    padding: 0.9rem 1.1rem; margin-bottom: 0.6rem; border-radius: 10px;
    font-size: 14px; font-weight: 500; color: #E9C04E;
    display: flex; justify-content: space-between; align-items: center;
}
.stNonRecyclable {
    background: rgba(94,128,173,0.08); border: 1px solid rgba(94,128,173,0.22);
    padding: 0.9rem 1.1rem; margin-bottom: 0.6rem; border-radius: 10px;
    font-size: 14px; font-weight: 500; color: #8ab0d8;
    display: flex; justify-content: space-between; align-items: center;
}
.stHazardous {
    background: rgba(194,84,85,0.08); border: 1px solid rgba(194,84,85,0.25);
    padding: 0.9rem 1.1rem; margin-bottom: 0.6rem; border-radius: 10px;
    font-size: 14px; font-weight: 500; color: #e07879;
    display: flex; justify-content: space-between; align-items: center;
}

.stButton > button {
    background: #4ade80 !important; color: #0d0f12 !important;
    border: none !important; border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important; font-weight: 700 !important;
    font-size: 14px !important; padding: 11px 26px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #22c55e !important;
    box-shadow: 0 6px 20px rgba(74,222,128,0.22) !important;
}

.empty-state {
    text-align: center; padding: 3rem 0;
    color: #3a4452; font-size: 14px;
}
.dash-footer {
    font-size: 11px; color: #2a3340;
    border-top: 1px solid #1e2228;
    padding: 1.5rem 0; margin-top: 2.5rem; letter-spacing: 0.4px;
}
hr { border-color: #1e2228 !important; }
</style>
""", unsafe_allow_html=True)

WASTE_PALETTE = {
    "Recyclable":     "#E9C04E",
    "Non-Recyclable": "#8ab0d8",
    "Hazardous":      "#e07879",
}
PLOTLY_BASE = dict(
    plot_bgcolor="#111418", paper_bgcolor="#111418",
    font=dict(family="DM Sans", color="#7a8694"),
    margin=dict(t=16, b=16, l=8, r=8),
)

# ── Session state ─────────────────────────────────────────────────────────────
if 'detection_history' not in st.session_state:
    st.session_state['detection_history'] = []
if 'webcam_running' not in st.session_state:
    st.session_state['webcam_running'] = False

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="icon">♻️</div>
        <div>
            <div class="name">EcoVision</div>
            <div class="version">● LIVE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="info-card"><div class="label">Model</div><div class="value">YOLOv8 Detection</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="info-card"><div class="label">Mode</div><div class="value">Real-time Webcam</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="info-card"><div class="label">Categories</div><div class="value">Recyclable · Non-Recyclable · Hazardous</div></div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:12px;color:#3a4452;line-height:1.7;'>Point your camera at any waste item. The model will classify it in real time.</p>", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="tag">♻ AI-Powered Detection</div>
    <h1>Intelligent<br>Waste <span>Segregation</span></h1>
    <p>Point your camera at any waste item and get instant AI-powered classification — recyclable, non-recyclable, or hazardous — in real time.</p>
</div>
<div class="badges-row">
    <div class="badge badge-recyclable"><div class="badge-dot dot-y"></div>Recyclable</div>
    <div class="badge badge-nonrecyclable"><div class="badge-dot dot-b"></div>Non-Recyclable</div>
    <div class="badge badge-hazardous"><div class="badge-dot dot-r"></div>Hazardous</div>
</div>
""", unsafe_allow_html=True)

# ── KPI row — always read fresh from session_state ────────────────────────────
def get_counts():
    h = st.session_state.get('detection_history', [])
    return (
        len(h),
        sum(1 for e in h if e['category'] == 'Recyclable'),
        sum(1 for e in h if e['category'] == 'Non-Recyclable'),
        sum(1 for e in h if e['category'] == 'Hazardous'),
    )

total, r_count, n_count, h_count = get_counts()

k1, k2, k3, k4 = st.columns(4)
def kpi(col, label, value):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>""", unsafe_allow_html=True)

kpi(k1, "📦 Total Detected",  total)
kpi(k2, "♻ Recyclable",       r_count)
kpi(k3, "🗑 Non-Recyclable",  n_count)
kpi(k4, "⚠ Hazardous",        h_count)

# ── Camera feed ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="detection-header" style="margin-top:2rem">
    <div class="detection-title">Live Camera Feed</div>
    <div class="live-dot">Live</div>
</div>
""", unsafe_allow_html=True)

model_path = Path(settings.DETECTION_MODEL)
try:
    model = helper.load_model(model_path)
except Exception as ex:
    st.error(f"Unable to load model: {model_path}")
    st.error(ex)
    st.stop()

helper.play_webcam(model)

# ── Charts + History — read FRESH from session_state after webcam rerun ───────
# This runs after st.rerun() is called inside play_webcam, so history is updated
history = st.session_state.get('detection_history', [])

# Refresh KPIs with latest counts
total, r_count, n_count, h_count = get_counts()

st.markdown("<hr>", unsafe_allow_html=True)
left_col, right_col = st.columns([1, 1], gap="large")

with left_col:
    st.markdown("<div class='sec-header'>Detection Breakdown</div>", unsafe_allow_html=True)

    if history:
        df = pd.DataFrame(history)

        # Bar chart
        cat_counts = df['category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']

        fig_bar = px.bar(
            cat_counts, x='Category', y='Count',
            color='Category', color_discrete_map=WASTE_PALETTE,
            text='Count',
        )
        fig_bar.update_traces(textposition='outside', marker_line_width=0)
        fig_bar.update_layout(
            **PLOTLY_BASE, showlegend=False,
            xaxis=dict(showgrid=False, title=None, color='#3a4452'),
            yaxis=dict(showgrid=True, gridcolor='#1e2228', title='Items', color='#3a4452'),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # Donut chart
        fig_pie = px.pie(
            values=cat_counts['Count'], names=cat_counts['Category'],
            color=cat_counts['Category'], color_discrete_map=WASTE_PALETTE,
            hole=0.55,
        )
        fig_pie.update_layout(
            **PLOTLY_BASE, showlegend=True,
            legend=dict(font=dict(color='#7a8694', size=12), bgcolor='rgba(0,0,0,0)'),
        )
        fig_pie.update_traces(marker=dict(line=dict(color='#0d0f12', width=2)))
        st.plotly_chart(fig_pie, use_container_width=True)

    else:
        st.markdown("<div class='empty-state'>Charts will appear here after detection starts</div>", unsafe_allow_html=True)

with right_col:
    st.markdown("<div class='sec-header'>Session History</div>", unsafe_allow_html=True)

    if history:
        cat_css = {
            'Recyclable':     ('stRecyclable',    '♻'),
            'Non-Recyclable': ('stNonRecyclable', '🗑'),
            'Hazardous':      ('stHazardous',     '⚠'),
        }
        for entry in reversed(history):
            css, icon = cat_css.get(entry['category'], ('stRecyclable', '•'))
            st.markdown(
                f"<div class='{css}'>"
                f"<span>{icon} &nbsp;<strong>{entry['item'].title()}</strong> · {entry['category']}</span>"
                f"<span style='font-size:11px;opacity:0.5;'>{entry['time']}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )

        if st.button("🗑 Clear History"):
            st.session_state['detection_history'] = []
            st.rerun()
    else:
        st.markdown("<div class='empty-state'>No items detected yet</div>", unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="dash-footer">
    EcoVision Waste Detection System &nbsp;·&nbsp; Powered by YOLOv8 &nbsp;·&nbsp; Built with Streamlit
</div>
""", unsafe_allow_html=True)