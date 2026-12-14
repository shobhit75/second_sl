import random
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AgentSphere | Agent Operations",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Visual system ---------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&display=swap');
      :root { --ink:#f4f5f7; --muted:#858b99; --line:#272b35; --panel:#14171e; --bg:#0c0e13; --accent:#a5f36b; }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
      .stApp { background:var(--bg); color:var(--ink); }
      [data-testid="stSidebar"] { background:#101219; border-right:1px solid var(--line); }
      [data-testid="stSidebar"] > div:first-child { padding-top:1.2rem; }
      [data-testid="stHeader"] { background:transparent; }
      .block-container { padding-top:2rem; max-width:1440px; }
      h1,h2,h3 { letter-spacing:-.035em; }
      .brand { display:flex; align-items:center; gap:10px; font-size:18px; font-weight:700; letter-spacing:-.04em; margin:4px 0 26px; }
      .brand-mark { width:29px;height:29px;border-radius:9px;background:var(--accent);color:#10140c;display:inline-flex;align-items:center;justify-content:center;font-size:17px;font-weight:700; }
      .eyebrow { color:var(--muted); text-transform:uppercase; letter-spacing:.12em; font:11px 'DM Mono',monospace; }
      .page-title { font-size:32px; font-weight:700; letter-spacing:-.05em; margin:3px 0 5px; }
      .subtle { color:var(--muted); font-size:13px; }
      .metric-card,.agent-card,.panel { background:var(--panel); border:1px solid var(--line); border-radius:13px; padding:18px; }
      .metric-label { color:var(--muted); font-size:12px; margin-bottom:9px; }
      .metric-value { color:var(--ink); font-size:27px; font-weight:650; letter-spacing:-.045em; }
      .metric-foot { color:#9aa1ad; font-size:11px; margin-top:8px; }
      .metric-up { color:var(--accent); }
      .section-head { font-size:17px; font-weight:650; letter-spacing:-.025em; margin:0 0 3px; }
      .agent-card { min-height:174px; padding:17px; margin:0 0 12px; }
      .agent-avatar { width:38px;height:38px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-size:19px;background:#232935;margin-bottom:13px; }
      .agent-name { font-weight:650; font-size:15px; margin-bottom:2px; }
      .agent-type { color:var(--muted);font-size:11px; }
      .tag { border:1px solid #2b3340;border-radius:20px;padding:3px 8px;font:10px 'DM Mono',monospace;color:#b9c1ce; }
      .status-dot { display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:6px;background:var(--accent); box-shadow:0 0 9px #a5f36b66; }
      .status-paused { background:#747b89; box-shadow:none; }
      .status-error { background:#ff6b6b; box-shadow:0 0 9px #ff6b6b66; }
      .small-mono { color:var(--muted);font:10px 'DM Mono',monospace; }
      .activity-row { border-bottom:1px solid var(--line); padding:12px 0; }
      .activity-row:last-child { border:0; }
      div[data-testid="stButton"] button { border-radius:8px; }
      div[data-testid="stButton"] button[kind="primary"] { background:var(--accent); color:#13180e; border:0; font-weight:650; }
      div[data-testid="stButton"] button[kind="primary"]:hover { background:#b7ff82; color:#13180e; }
      .stTextInput input,.stSelectbox div[data-baseweb="select"] { background:#14171e; border-color:#292e38; }
      .stProgress > div > div { background:var(--accent); }
      hr { border-color:var(--line); }
      .sidebar-foot { color:#777e8b;font:10px 'DM Mono',monospace;margin-top:30px; }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULT_AGENTS = [
    {"name":"Research Scout","type":"Research","icon":"⌕","status":"Running","model":"Claude 3.5 Sonnet","runs":1284,"success":98.4,"updated":"2 min ago","color":"#b3a0ff","description":"Finds, compares, and synthesizes information from trusted sources."},
    {"name":"Support Copilot","type":"Customer success","icon":"◈","status":"Running","model":"GPT-4o","runs":856,"success":96.8,"updated":"5 min ago","color":"#83d6ff","description":"Resolves common customer questions and routes complex issues."},
    {"name":"Data Analyst","type":"Analytics","icon":"▥","status":"Running","model":"Claude 3.5 Sonnet","runs":542,"success":99.1,"updated":"11 min ago","color":"#a5f36b","description":"Turns business questions into clear analysis and useful charts."},
    {"name":"Inbox Triage","type":"Productivity","icon":"↗","status":"Paused","model":"GPT-4o mini","runs":391,"success":94.2,"updated":"1 hour ago","color":"#ffc878","description":"Labels incoming messages, drafts replies, and flags priorities."},
    {"name":"Content Studio","type":"Marketing","icon":"✳","status":"Running","model":"Gemini 1.5 Pro","runs":276,"success":97.6,"updated":"18 min ago","color":"#ff9db4","description":"Creates on-brand campaign copy and repurposes long-form content."},
    {"name":"QA Sentinel","type":"Engineering","icon":"⌘","status":"Error","model":"GPT-4o","runs":163,"success":89.6,"updated":"32 min ago","color":"#ff8585","description":"Checks releases for regressions and summarizes test failures."},
]

if "agents" not in st.session_state:
    st.session_state.agents = [dict(a) for a in DEFAULT_AGENTS]
if "activity" not in st.session_state:
    st.session_state.activity = [
        ("Research Scout", "Completed competitive landscape scan", "2 min ago", "Completed"),
        ("Support Copilot", "Resolved ticket #4821 · Billing question", "5 min ago", "Completed"),
        ("Data Analyst", "Generated weekly revenue summary", "11 min ago", "Completed"),
        ("QA Sentinel", "Build check failed · staging deployment", "32 min ago", "Needs attention"),
        ("Content Studio", "Drafted product launch email", "42 min ago", "Completed"),
        ("Research Scout", "Added 8 sources to market brief", "1 hr ago", "Completed"),
    ]

agents = st.session_state.agents

# --- Sidebar ---------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">◉</span> AgentSphere</div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Workspace</div>', unsafe_allow_html=True)
    workspace = st.selectbox("Workspace", ["Acme Studio", "Personal workspace", "Demo workspace"], label_visibility="collapsed")
    st.markdown("<br>", unsafe_allow_html=True)
    selected_page = st.radio("Navigate", ["Overview", "Agents", "Activity", "Settings"], label_visibility="collapsed")
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Quick stats</div>', unsafe_allow_html=True)
    running_count = sum(a["status"] == "Running" for a in agents)
    st.caption(f"🟢  {running_count} agents running")
    st.caption(f"◷  {sum(a['runs'] for a in agents):,} total runs")
    st.markdown('<div class="sidebar-foot">AGENTSPHERE · WORKSPACE V1.0</div>', unsafe_allow_html=True)

# --- Header ----------------------------------------------------------------
left, right = st.columns([5, 1.25], vertical_alignment="center")
with left:
    st.markdown('<div class="eyebrow">WORKSPACE / OVERVIEW</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">Your agent fleet</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtle">Monitor, manage, and scale your AI workforce in {workspace}.</div>', unsafe_allow_html=True)
with right:
    if st.button("＋  Create agent", type="primary", use_container_width=True):
        st.session_state.show_create = not st.session_state.get("show_create", False)

if st.session_state.get("show_create", False):
    with st.container(border=True):
        st.markdown("#### Create a new agent")
        with st.form("create_agent_form", clear_on_submit=True):
            c1, c2, c3 = st.columns([2, 1.5, 1.5])
            name = c1.text_input("Agent name", placeholder="e.g. Lead Qualifier")
            kind = c2.selectbox("Role", ["Research", "Customer success", "Analytics", "Productivity", "Marketing", "Engineering", "Other"])
            model = c3.selectbox("Model", ["Claude 3.5 Sonnet", "GPT-4o", "GPT-4o mini", "Gemini 1.5 Pro"])
            description = st.text_input("What should this agent do?", placeholder="Describe its primary responsibility")
            submitted = st.form_submit_button("Create agent", type="primary")
            if submitted:
                if not name.strip():
                    st.error("Enter a name for the agent.")
                else:
                    st.session_state.agents.insert(0, {"name":name.strip(),"type":kind,"icon":"✦","status":"Paused","model":model,"runs":0,"success":100.0,"updated":"just now","color":"#a5f36b","description":description or "A newly created AI agent, ready to be configured."})
                    st.session_state.activity.insert(0, (name.strip(), "Agent created", "just now", "Created"))
                    st.session_state.show_create = False
                    st.success(f"{name.strip()} is ready to configure.")
                    st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# --- Metrics ---------------------------------------------------------------
total_runs = sum(a["runs"] for a in agents)
avg_success = sum(a["success"] for a in agents) / max(len(agents), 1)
metrics = st.columns(4)
metric_data = [
    ("ACTIVE AGENTS", f"{running_count:02d}", "of %02d agents" % len(agents)),
    ("TOTAL RUNS", f"{total_runs:,}", "↑ 18.6% this week"),
    ("SUCCESS RATE", f"{avg_success:.1f}%", "↑ 2.4% this week"),
    ("TIME SAVED", "186.4h", "↑ 12.8h this week"),
]
for col, (label, value, foot) in zip(metrics, metric_data):
    with col:
        st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-foot"><span class="metric-up">{foot.split(" ")[0]}</span> {" ".join(foot.split(" ")[1:])}</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- Agent list and activity ----------------------------------------------
main_col, side_col = st.columns([1.8, 1], gap="large")
with main_col:
    h1, h2 = st.columns([3, 1], vertical_alignment="center")
    with h1:
        st.markdown('<div class="section-head">Agents</div><div class="subtle">Your AI workforce, at a glance</div>', unsafe_allow_html=True)
    with h2:
        status_filter = st.selectbox("Filter", ["All agents", "Running", "Paused", "Error"], label_visibility="collapsed")
    search = st.text_input("Search agents", placeholder="⌕  Search by name, role, or model", label_visibility="collapsed")

    shown = [a for a in agents if (status_filter == "All agents" or a["status"] == status_filter) and search.lower() in (a["name"] + a["type"] + a["model"]).lower()]
    if not shown:
        st.info("No agents match that search. Try a different filter or create a new agent.")
    for i in range(0, len(shown), 2):
        card_cols = st.columns(2, gap="small")
        for col, agent in zip(card_cols, shown[i:i+2]):
            with col:
                status_class = {"Running":"", "Paused":"status-paused", "Error":"status-error"}.get(agent["status"], "status-paused")
                st.markdown(
                    f'<div class="agent-card"><div style="display:flex;justify-content:space-between;align-items:flex-start"><div class="agent-avatar" style="color:{agent["color"]}">{agent["icon"]}</div><span class="tag"><span class="status-dot {status_class}"></span>{agent["status"].upper()}</span></div><div class="agent-name">{agent["name"]}</div><div class="agent-type">{agent["type"]} &nbsp;·&nbsp; {agent["model"]}</div><div style="display:flex;justify-content:space-between;margin-top:17px"><span class="small-mono">{agent["runs"]:,} RUNS</span><span class="small-mono">{agent["success"]:.1f}% SUCCESS</span></div></div>',
                    unsafe_allow_html=True,
                )
                b1, b2, b3 = st.columns([1, 1, 1.3])
                with b1:
                    if agent["status"] in ("Running", "Error"):
                        if st.button("Ⅱ Pause", key=f"pause_{agent['name']}", use_container_width=True):
                            agent["status"] = "Paused"
                            st.rerun()
                    else:
                        if st.button("▶ Run", key=f"run_{agent['name']}", use_container_width=True):
                            agent["status"] = "Running"
                            agent["updated"] = "just now"
                            st.rerun()
                with b2:
                    if st.button("⋯", key=f"more_{agent['name']}", use_container_width=True):
                        st.session_state[f"details_{agent['name']}"] = not st.session_state.get(f"details_{agent['name']}", False)
                with b3:
                    st.caption(f"Updated {agent['updated']}")
                if st.session_state.get(f"details_{agent['name']}", False):
                    st.info(agent["description"])

with side_col:
    st.markdown('<div class="section-head">Activity</div><div class="subtle">The latest from your agents</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    for agent_name, event, when, outcome in st.session_state.activity[:8]:
        color = "#ff8585" if outcome == "Needs attention" else "#a5f36b"
        st.markdown(f'<div class="activity-row"><div style="display:flex;justify-content:space-between;gap:10px"><strong style="font-size:12px">{agent_name}</strong><span class="small-mono">{when}</span></div><div style="font-size:12px;color:#aeb4c0;margin:5px 0">{event}</div><div style="font:10px DM Mono,monospace;color:{color}">● {outcome.upper()}</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="panel"><div class="section-head">Weekly activity</div><div class="subtle">Agent runs · last 7 days</div>', unsafe_allow_html=True)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    random.seed(12)
    chart = pd.DataFrame({"Runs": [random.randint(42, 110) for _ in days]}, index=days)
    st.bar_chart(chart, height=180, color="#a5f36b")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown('<div class="small-mono" style="text-align:center">AGENTSPHERE · BUILT FOR HUMANS AND THEIR AGENTS</div>', unsafe_allow_html=True)
