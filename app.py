import streamlit as st
import pandas as pd
from datetime import date, timedelta
import calendar
import time

from data import load_data, add_entry, is_setup_done, reset_data
from predict import (get_next_period, get_current_phase,
                     build_phase_map, get_phase_dates)
from tips import get_phase_tips, get_notification, PHASE_TIPS
from auth import register_user, login_user
from logo import LOGO_SVG, LOGO_SMALL

st.set_page_config(page_title="CycleSync", page_icon="🌸", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #fff5f8; }
    h1, h2, h3 { color: #880e4f; }
    .notification-box {
        background: #fce4ec; border-left: 6px solid #e91e63;
        border-radius: 10px; padding: 16px 20px; margin: 12px 0; font-size: 15px;
    }
    .phase-card { padding: 16px 20px; border-radius: 12px; margin: 8px 0; font-size: 14px; }
    .phase-date { font-size: 12px; opacity: 0.8; margin-top: 4px; }
    .cal-grid { display:grid; grid-template-columns:repeat(7,1fr); gap:4px; margin-bottom:20px; }
    .cal-day { text-align:center; padding:8px 4px; border-radius:8px; font-size:13px; font-weight:500; min-height:48px; }
    .day-header { text-align:center; font-weight:700; font-size:12px; color:#880e4f; padding:4px; }
    .empty-day  { background:transparent; }
    .menstrual  { background:#ffcdd2; color:#b71c1c; border:2px solid #ef9a9a; }
    .follicular { background:#f3e5f5; color:#6a1b9a; border:2px solid #ce93d8; }
    .ovulation  { background:#e8f5e9; color:#1b5e20; border:2px solid #a5d6a7; }
    .luteal     { background:#fff9c4; color:#f57f17; border:2px solid #fff176; }
    .today-ring { outline:3px solid #e91e63; outline-offset:2px; }
    .month-title { color:#880e4f; font-size:18px; font-weight:700; margin:18px 0 8px 0; }
</style>
""", unsafe_allow_html=True)

PHASE_EMOJI = {
    "menstrual": "🩸", "follicular": "🌱",
    "ovulation": "🌟", "luteal": "🌙"
}

def render_calendar(year, month, phase_map):
    today = date.today()
    cal = calendar.monthcalendar(year, month)
    html = f'<div class="month-title">{calendar.month_name[month]} {year}</div>'
    html += '<div class="cal-grid">'
    for d in ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]:
        html += f'<div class="day-header">{d}</div>'
    for week in cal:
        for day in week:
            if day == 0:
                html += '<div class="cal-day empty-day"></div>'
            else:
                d = date(year, month, day)
                phase = phase_map.get(d, "")
                cls = phase if phase else "empty-day"
                ring = " today-ring" if d == today else ""
                emoji = PHASE_EMOJI.get(phase, "")
                html += (f'<div class="cal-day {cls}{ring}">'
                         f'<div>{day}</div>'
                         f'<div style="font-size:10px">{emoji}</div></div>')
    html += '</div>'
    return html

# ── SPLASH SCREEN ──
if "splash_done" not in st.session_state:
    st.session_state.splash_done = False

if not st.session_state.splash_done:
    st.markdown(f"""
    <div style="display:flex; flex-direction:column; align-items:center;
                justify-content:center; min-height:80vh; text-align:center;">
        {LOGO_SVG}
        <h1 style="color:#880e4f; font-size:42px; margin:16px 0 6px 0;
                   font-family:Georgia;">CycleSync</h1>
        <p style="color:#9c27b0; font-size:18px; font-style:italic; margin:0;">
            "Know your body. Trust your rhythm. Embrace your cycle." 🌸
        </p>
        <p style="color:#bbb; font-size:13px; margin-top:24px;">Loading your experience...</p>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2.5)
    st.session_state.splash_done = True
    st.rerun()

# ── LOGIN / SIGNUP ──
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if not st.session_state.logged_in:
    col_l, col_m, col_r = st.columns([1, 2, 1])
    with col_m:
       logo_html = (
        "<div style='text-align:center; margin-bottom:24px;'>"
        + LOGO_SVG
        + "<h2 style='color:#880e4f; font-family:Georgia; margin:10px 0 4px;'>CycleSync</h2>"
        + "<p style='color:#9c27b0; font-style:italic; font-size:13px;'>Know your body. Trust your rhythm.</p>"
        + "</div>"
    )
    st.markdown(logo_html, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🔑 Sign In", "✨ Sign Up"])

    with tab1:
            st.markdown("#### Welcome back!")
            email    = st.text_input("Email", key="li_email",
                                     placeholder="you@email.com")
            password = st.text_input("Password", type="password",
                                     key="li_pass", placeholder="Enter password")
            if st.button("Sign In →", use_container_width=True, key="li_btn"):
                if not email or not password:
                    st.error("Please fill all fields!")
                else:
                    ok, name, msg = login_user(email, password)
                    if ok:
                        st.session_state.logged_in = True
                        st.session_state.user_name = name
                        st.success(f"Welcome back, {name}! 🌸")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(msg)

    with tab2:
            st.markdown("#### Create your account")
            name      = st.text_input("Your Name", key="su_name",
                                      placeholder="e.g. Hasmitha")
            email2    = st.text_input("Email", key="su_email",
                                      placeholder="you@email.com")
            password2 = st.text_input("Password", type="password",
                                      key="su_pass", placeholder="Min 6 characters")
            if st.button("Create Account →", use_container_width=True, key="su_btn"):
                if not name or not email2 or not password2:
                    st.error("Please fill all fields!")
                elif len(password2) < 6:
                    st.error("Password must be at least 6 characters!")
                else:
                    ok, msg = register_user(name, email2, password2)
                    if ok:
                        st.success("Account created! Please sign in 🌸")
                    else:
                        st.error(msg)
    st.stop()

# ── SETUP SCREEN ──
if not is_setup_done():
    st.markdown(f"""
    <div style="text-align:center; margin-bottom:8px;">
        {LOGO_SMALL}
        <h2 style="color:#880e4f;">Welcome, {st.session_state.user_name}! 🌸</h2>
        <p style="color:#aaa;">Enter your last 2 period dates to get started</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🩸 Period 1 (older one)**")
        s1 = st.date_input("Start Date", value=date.today()-timedelta(days=56), key="s1")
        e1 = st.date_input("End Date",   value=date.today()-timedelta(days=51), key="e1")
    with col2:
        st.markdown("**🩸 Period 2 (most recent one)**")
        s2 = st.date_input("Start Date", value=date.today()-timedelta(days=28), key="s2")
        e2 = st.date_input("End Date",   value=date.today()-timedelta(days=23), key="e2")
    if st.button("✅ Start Tracking", use_container_width=True):
        if e1 < s1 or e2 < s2:
            st.error("End date cannot be before start date!")
        elif s2 <= s1:
            st.error("Period 2 should be more recent than Period 1!")
        else:
            add_entry(s1, e1)
            add_entry(s2, e2)
            st.success("All set! Loading CycleSync...")
            st.rerun()
    st.stop()

# ── MAIN APP ──
df = load_data()
df["start_date"] = pd.to_datetime(df["start_date"], format="mixed")

next_period, avg_cycle, avg_period = get_next_period(df)
current_phase, day_in_cycle        = get_current_phase(df)
phase_map                          = build_phase_map(df)
phase_dates                        = get_phase_dates(df)
days_until                         = (next_period - date.today()).days
tips_data                          = get_phase_tips(current_phase)
sidebar_html = (
    "<div style='text-align:center; margin-bottom:16px;'>"
    + LOGO_SMALL
    + "<div style='font-weight:700; color:#880e4f; font-size:16px;'>CycleSync</div>"
    + f"<div style='font-size:12px; color:#9c27b0;'>Hi, {st.session_state.user_name}! 🌸</div>"
    + "</div>"
)
st.sidebar.markdown(sidebar_html, unsafe_allow_html=True)

page = st.sidebar.radio("Go to", ["🏠 Home","📅 Calendar","💡 Tips"])

if st.sidebar.button("🔄 Reset / Re-enter Dates"):
    reset_data()
    st.rerun()

if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.session_state.user_name = ""
    st.session_state.splash_done = False
    st.rerun()

# ── HOME ──
if page == "🏠 Home":
    st.title(f"🌸 Welcome, {st.session_state.user_name}!")
    st.markdown(
        f'<div class="notification-box"><b>🔔 {get_notification(current_phase)}</b></div>',
        unsafe_allow_html=True)
    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📅 Day in Cycle", f"Day {day_in_cycle}")
    c2.metric("🔮 Next Period", str(next_period),
              f"In {days_until} days" if days_until > 0 else "Today!")
    c3.metric("📏 Avg Cycle",  f"{avg_cycle} days")
    c4.metric("🩸 Avg Period", f"{avg_period} days")
    st.markdown("---")
    st.subheader("Your Cycle Phases This Cycle")
    for key, info in PHASE_TIPS.items():
        border = "3px solid #e91e63" if key == current_phase else f"1px solid #ddd"
        active = " ← You are here!" if key == current_phase else ""
        pd_info = phase_dates[key]
        st.markdown(f"""
        <div class="phase-card" style="background:{info['color']}; border:{border}">
            <b>{info['title']}{active}</b>
            <div class="phase-date">📅 {pd_info['from']} → {pd_info['to']}</div>
        </div>""", unsafe_allow_html=True)

# ── CALENDAR ──
elif page == "📅 Calendar":
    st.title("📅 6-Month Calendar")
    st.markdown("""
    <div style="display:flex;gap:20px;flex-wrap:wrap;margin-bottom:16px">
        <span>🩸 Menstrual</span><span>🌱 Follicular</span>
        <span>🌟 Ovulation</span><span>🌙 Luteal</span>
    </div>""", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    for i in range(6):
        target = (date.today().replace(day=1) + timedelta(days=i*31)).replace(day=1)
        html = render_calendar(target.year, target.month, phase_map)
        if i % 2 == 0:
            col_a.markdown(html, unsafe_allow_html=True)
        else:
            col_b.markdown(html, unsafe_allow_html=True)
# ── TIPS ──
elif page == "💡 Tips":
    st.title("💡 Health Tips")
    st.markdown(f"**Today: Day {day_in_cycle} — {tips_data['title']}**")
    st.markdown("---")
    for key, info in PHASE_TIPS.items():
        active  = key == current_phase
        border  = "3px solid #e91e63" if active else "1px solid #ddd"
        label   = " ← You are here!" if active else ""
        pd_info = phase_dates[key]
        tips_html = "".join([f"<li style='margin:6px 0'>{t}</li>"
                             for t in info["tips"]])
        st.markdown(f"""
        <div style="background:{info['color']};border:{border};
                    border-radius:14px;padding:18px;margin:10px 0">
            <b style="font-size:15px">{info['title']}{label}</b>
            <div style="font-size:12px;opacity:0.8;margin:6px 0 10px 0">
                📅 {pd_info['from']} → {pd_info['to']}
            </div>
            <ul style="margin:0;padding-left:18px">{tips_html}</ul>
        </div>""", unsafe_allow_html=True)