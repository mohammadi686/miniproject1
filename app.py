import streamlit as st
import pandas as pd
from datetime import datetime
import random
import os

try:
    from supabase import create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

# -------------------- PAGE CONFIG & RESPONSIVE CSS --------------------
st.set_page_config(
    page_title="Campusly — Smart Campus Help Desk & Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    section[data-testid="stMain"] > div[data-testid="stMainBlockContainer"] {
        max-width: 1200px;
        padding-top: 1.25rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .campusly-banner {
        background: linear-gradient(135deg, #0A317A 0%, #1D82E8 100%);
        padding: 1.25rem 1.5rem;
        border-radius: 1rem;
        color: white;
        margin-bottom: 1.25rem;
    }
    .zone-card {
        padding: 0.9rem 1rem;
        border-radius: 0.85rem;
        border: 1px solid #E2E8F0;
        margin-bottom: 0.65rem;
    }
    .zone-low { background-color: #ECFDF5; border-color: #A7F3D0; color: #064E3B; }
    .zone-mod { background-color: #FFFBEB; border-color: #FDE68A; color: #78350F; }
    .zone-hot { background-color: #FFF1F2; border-color: #FECDD3; color: #881337; }
    .kpi-box {
        background: white;
        padding: 1rem 1.15rem;
        border-radius: 0.9rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(10, 49, 122, 0.04);
    }
    button[data-baseweb="tab"] {
        padding: 0.6rem 0.9rem !important;
        font-size: 0.9rem !important;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- DEFAULT SEED DATA --------------------
CAMPUS_ZONES = [
    {"id": "Main Academic Block", "icon": "🏛️", "desc": "Lecture halls, seminar rooms & faculty offices"},
    {"id": "Central Library", "icon": "📚", "desc": "Digital reading room, archives & Wi-Fi study pods"},
    {"id": "Student Hostels", "icon": "🏢", "desc": "Boys & Girls residential blocks, water & Wi-Fi"},
    {"id": "Campus Cafeteria", "icon": "🍽️", "desc": "Main food court, hygiene & seating area"},
    {"id": "Labs & Innovation Center", "icon": "💻", "desc": "Computer centers, IoT & electronics labs"},
    {"id": "Sports Complex", "icon": "⚽", "desc": "Indoor stadium, gym & outdoor courts"},
    {"id": "Admin Block", "icon": "📋", "desc": "Admissions office, accounts & registrar desk"},
    {"id": "Main Auditorium", "icon": "🎭", "desc": "Main seminar hall, AV & air conditioning"},
]

DEFAULT_COMPLAINTS = [
    {"id": "CMP-1041", "studentName": "Rohan Kulkarni", "zone": "Student Hostels", "category": "Wi-Fi / IT", "priority": "High", "description": "High packet loss and frequent Wi-Fi disconnects on Hostel Block B 3rd floor.", "status": "Open", "remarks": "Network team assigned for router inspection.", "timestamp": "Dec 07, 09:30 AM"},
    {"id": "CMP-1042", "studentName": "Sneha Nair", "zone": "Student Hostels", "category": "Hostel & Mess", "priority": "High", "description": "Solar water heater not functioning in Wing A washrooms since morning.", "status": "In Progress", "remarks": "Plumbing & electrical technician dispatched.", "timestamp": "Dec 07, 10:15 AM"},
    {"id": "CMP-1043", "studentName": "Karthik Reddy", "zone": "Student Hostels", "category": "Cleanliness", "priority": "Medium", "description": "Corridor waste bins need extra evening clearance.", "status": "Open", "remarks": "Pending housekeeping supervisor review.", "timestamp": "Dec 07, 11:05 AM"},
    {"id": "CMP-1044", "studentName": "Ananya Verma", "zone": "Labs & Innovation Center", "category": "Lab Equipment", "priority": "High", "description": "4 workstations in AI Lab 2 require CUDA driver updates for project work.", "status": "In Progress", "remarks": "Lab assistant updating GPU drivers today.", "timestamp": "Dec 07, 11:40 AM"},
    {"id": "CMP-1045", "studentName": "Vikramaditya Rao", "zone": "Labs & Innovation Center", "category": "Infrastructure", "priority": "Medium", "description": "Projector HDMI port loose in Lab 4.", "status": "Open", "remarks": "Awaiting AV spare cable.", "timestamp": "Dec 07, 12:10 PM"},
    {"id": "CMP-1046", "studentName": "Meera Iyer", "zone": "Campus Cafeteria", "category": "Cleanliness", "priority": "Low", "description": "Handwash dispenser near counter 2 is empty.", "status": "Resolved", "remarks": "Refilled and sanitized by cafeteria staff.", "timestamp": "Dec 06, 04:20 PM"},
    {"id": "CMP-1047", "studentName": "Siddharth Joshi", "zone": "Main Academic Block", "category": "Infrastructure", "priority": "Medium", "description": "AC cooling low in Lecture Hall 204 during afternoon session.", "status": "Open", "remarks": "HVAC maintenance scheduled.", "timestamp": "Dec 07, 01:15 PM"},
]

DEFAULT_SEATS = [
    {"code": "CSE", "name": "Computer Science & Engineering", "total": 180, "filled": 168, "cutoff": "96.5% / Rank 4,200"},
    {"code": "AIML", "name": "Artificial Intelligence & Machine Learning", "total": 120, "filled": 112, "cutoff": "95.8% / Rank 5,100"},
    {"code": "IT", "name": "Information Technology", "total": 120, "filled": 101, "cutoff": "93.2% / Rank 7,800"},
    {"code": "ECE", "name": "Electronics & Communication Engg.", "total": 120, "filled": 92, "cutoff": "89.5% / Rank 12,400"},
    {"code": "MECH", "name": "Mechanical Engineering", "total": 90, "filled": 58, "cutoff": "81.0% / Rank 22,000"},
    {"code": "CIVIL", "name": "Civil Engineering", "total": 60, "filled": 34, "cutoff": "76.5% / Rank 29,500"},
]

DEFAULT_PLACEMENTS = [
    {"id": "PLC-1", "company": "Google Cloud India", "role": "Software Engineer — University Grad", "package": "28.5 LPA", "date": "Dec 18, 2026", "minCgpa": 8.5, "maxBacklogs": 0, "skills": ["Data Structures", "Algorithms", "Python", "System Design", "Cloud Computing"]},
    {"id": "PLC-2", "company": "Microsoft", "role": "Associate Software Developer", "package": "24.0 LPA", "date": "Dec 22, 2026", "minCgpa": 8.0, "maxBacklogs": 0, "skills": ["Data Structures", "C++", "React", "SQL", "Problem Solving"]},
    {"id": "PLC-3", "company": "Deloitte Consulting", "role": "Analyst — Technology & Transformation", "package": "9.2 LPA", "date": "Jan 05, 2027", "minCgpa": 7.0, "maxBacklogs": 0, "skills": ["SQL", "Python", "Communication", "Data Analytics"]},
    {"id": "PLC-4", "company": "TCS Digital", "role": "Systems Engineer Specialist", "package": "7.5 LPA", "date": "Jan 12, 2027", "minCgpa": 6.5, "maxBacklogs": 1, "skills": ["Java", "SQL", "Web Development", "Aptitude"]},
]

# -------------------- PERSISTENT DATABASE LAYER (SUPABASE) --------------------
@st.cache_resource
def get_supabase_client():
    if not SUPABASE_AVAILABLE:
        return None
    try:
        url = st.secrets.get("SUPABASE_URL", "")
        key = st.secrets.get("SUPABASE_KEY", "")
        if url and key:
            return create_client(url, key)
    except Exception:
        pass
    return None

def save_state():
    """Persist all live data to Supabase so changes survive refreshes and reboots."""
    db = get_supabase_client()
    if db is None:
        return
    try:
        rows = [
            {"key": "admin_password", "value": st.session_state.admin_password},
            {"key": "complaints", "value": st.session_state.complaints},
            {"key": "seats", "value": st.session_state.seats},
            {"key": "placements", "value": st.session_state.placements},
        ]
        db.table("campusly_store").upsert(rows).execute()
    except Exception as e:
        st.warning(f"Cloud sync warning: {e}")

def load_state():
    """Load persisted data from Supabase; seed defaults if database is empty."""
    db = get_supabase_client()
    stored = {}
    if db is not None:
        try:
            res = db.table("campusly_store").select("*").execute()
            stored = {row["key"]: row["value"] for row in (res.data or [])}
        except Exception:
            stored = {}

    st.session_state.admin_password = stored.get("admin_password", "campus2026")
    st.session_state.complaints = stored.get("complaints", [c.copy() for c in DEFAULT_COMPLAINTS])
    st.session_state.seats = stored.get("seats", [s.copy() for s in DEFAULT_SEATS])
    st.session_state.placements = stored.get("placements", [p.copy() for p in DEFAULT_PLACEMENTS])

    if db is not None and not stored:
        save_state()

# -------------------- SESSION STATE INITIALIZATION --------------------
if "initialized" not in st.session_state:
    load_state()
    st.session_state.initialized = True
if "user" not in st.session_state:
    st.session_state.user = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hi! 👋 I'm **Campusly AI**. Ask me about campus complaint hotspots, vacant admission seats, or placement CGPA & skill requirements!"}
    ]

# -------------------- HELPER: AI RESPONSE ENGINE --------------------
def generate_bot_reply(query: str) -> str:
    q = query.lower()
    active = [c for c in st.session_state.complaints if c["status"] != "Resolved"]

    if any(k in q for k in ["seat", "admission", "branch", "cse", "aiml", "vacant"]):
        lines = [f"- **{s['code']}**: {max(0, s['total'] - s['filled'])} of {s['total']} vacant (Cut-off: {s['cutoff']})" for s in st.session_state.seats]
        return "Here is the live admission seat availability:\n\n" + "\n".join(lines)

    if any(k in q for k in ["placement", "skill", "cgpa", "company", "eligible", "drive"]):
        lines = [f"- **{p['company']}** ({p['package']}): Min CGPA **{p['minCgpa']}** | Skills: {', '.join(p['skills'])}" for p in st.session_state.placements]
        return "Upcoming campus placement drives:\n\n" + "\n".join(lines)

    if any(k in q for k in ["hotspot", "complaint", "issue", "heatmap", "zone"]):
        counts = {}
        for c in active:
            counts[c["zone"]] = counts.get(c["zone"], 0) + 1
        if not counts:
            return "All campus zones currently have **0 active complaints**!"
        top_zone, top_count = max(counts.items(), key=lambda x: x[1])
        return f"There are currently **{len(active)} active issues**. The top hotspot is **{top_zone}** with **{top_count} open complaint(s)**."

    return "I can help you check **live admission seat counts**, inspect **campus complaint hotspots**, or review **placement eligibility & required skills**."

# -------------------- 1. LOGIN GATE --------------------
if st.session_state.user is None:
    col_left, col_right = st.columns([1, 1.2], gap="large")

    with col_left:
        if os.path.exists("logo.png"):
            st.image("logo.png", width=280)
        else:
            st.markdown("## 🎓 Campusly")
        st.markdown("### Smart Campus Help Desk & Student Portal")
        st.write("One unified academic hub for instant campus issue resolution with live zone heatmaps, real-time admission seat tracking, and placement readiness.")
        st.info(
            "• **Help Desk & Heatmap:** Live zone complaint density\n"
            "• **Admission Seat Tracker:** Real-time branch vacancies\n"
            "• **Placement Portal:** CGPA & skill-gap analyzer"
        )

    with col_right:
        role_tab = st.radio("Select Access Role", ["Student Access", "Admin Control"], horizontal=True)

        if role_tab == "Student Access":
            with st.form("student_login_form"):
                st.subheader("Welcome, Student!")
                s_name = st.text_input("Student Full Name *", placeholder="e.g., Aarav Sharma")
                c1, c2 = st.columns(2)
                s_roll = c1.text_input("Roll No / Application ID", placeholder="e.g., 24CS108")
                s_branch = c2.selectbox("Department / Interest", ["CSE", "AIML", "ECE", "IT", "MECH", "CIVIL", "Prospective Applicant"])
                if st.form_submit_button("Enter Campusly Portal →", use_container_width=True, type="primary"):
                    if s_name.strip():
                        load_state()  # Sync latest database state on login
                        st.session_state.user = {"role": "student", "name": s_name.strip(), "roll": s_roll.strip(), "branch": s_branch}
                        st.rerun()
                    else:
                        st.error("Please enter your full name.")
        else:
            with st.form("admin_login_form"):
                st.subheader("Administrator Login")
                admin_pwd = st.text_input("Admin Security Password *", type="password", placeholder="Enter admin password...")
                if st.form_submit_button("Unlock Admin Control Center 🔒", use_container_width=True, type="primary"):
                    load_state()  # Sync latest admin password from database
                    if admin_pwd == st.session_state.admin_password:
                        st.session_state.user = {"role": "admin", "name": "Campus Administrator"}
                        st.rerun()
                    else:
                        st.error("Invalid admin password. Please try again.")
    st.stop()

# -------------------- 2. MAIN APPLICATION SHELL --------------------
user = st.session_state.user

# Sidebar: Profile + Campusly AI Chatbot
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=180)
    else:
        st.markdown("## 🎓 Campusly")

    st.success(f"**{user['name']}**\n\nRole: `{user['role'].upper()}`")
    if st.button("Switch Role / Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    st.divider()
    st.markdown("### ✨ Campusly AI Assistant")
    chat_container = st.container(height=300)
    with chat_container:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if prompt := st.chat_input("Ask about hotspots, seats, skills..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        reply = generate_bot_reply(prompt)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

# Top Header Bar
head_logo, head_user, head_sync, head_logout = st.columns([2.0, 1.2, 0.7, 0.7])
with head_logo:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=210)
    else:
        st.markdown("## 🎓 Campusly")
with head_user:
    st.markdown(f"**{user['name']}**  \nRole: `{user['role'].upper()}`")
with head_sync:
    if st.button("🔄 Refresh", use_container_width=True, help="Pull latest updates from database"):
        load_state()
        st.toast("Synced latest campus data!")
        st.rerun()
with head_logout:
    if st.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

if get_supabase_client() is None:
    st.caption("⚠️ Running in temporary memory mode. Add `SUPABASE_URL` and `SUPABASE_KEY` in Streamlit Secrets to persist changes permanently.")

st.divider()

# Top KPI Strip
active_complaints = [c for c in st.session_state.complaints if c["status"] != "Resolved"]
resolved_complaints = [c for c in st.session_state.complaints if c["status"] == "Resolved"]
zone_counts = {}
for c in active_complaints:
    zone_counts[c["zone"]] = zone_counts.get(c["zone"], 0) + 1
top_hotspot = max(zone_counts.items(), key=lambda x: x[1])[0] if zone_counts else "None"

total_seats = sum(s["total"] for s in st.session_state.seats)
filled_seats = sum(s["filled"] for s in st.session_state.seats)
vacant_seats = max(0, total_seats - filled_seats)

k1, k2, k3, k4 = st.columns(4)
k1.metric("🔥 Active Campus Issues", len(active_complaints), f"Hotspot: {top_hotspot}", delta_color="inverse")
k2.metric("✅ Resolved Tickets", len(resolved_complaints), "Live Sync")
k3.metric("🎓 Vacant Admission Seats", vacant_seats, f"Out of {total_seats} total")
k4.metric("💼 Upcoming Drives", len(st.session_state.placements), "2026–27 Season")

st.write("")

# Navigation Tabs
tab_names = ["🔥 Help Desk & Heatmap", "🎓 Admission Seat Tracker", "💼 Placement Requirements", "✨ Campusly AI Assistant"]
if user["role"] == "admin":
    tab_names.append("🛡️ Admin Control Center")

tabs = st.tabs(tab_names)

# -------------------- TAB 1: HELP DESK & HEATMAP --------------------
with tabs[0]:
    col_map, col_form = st.columns([1.35, 1], gap="large")

    with col_map:
        st.subheader("Campus Complaint Density Heatmap")
        st.caption("🟢 Low (0–1)  |  🟡 Moderate (2)  |  🔴 Hotspot (3+)")

        z_cols = st.columns(2)
        for idx, z in enumerate(CAMPUS_ZONES):
            cnt = zone_counts.get(z["id"], 0)
            css_class = "zone-hot" if cnt >= 3 else ("zone-mod" if cnt == 2 else "zone-low")
            label = "Hotspot" if cnt >= 3 else ("Moderate" if cnt == 2 else "Low")
            with z_cols[idx % 2]:
                st.markdown(f"""
                <div class="zone-card {css_class}">
                    <div style="display:flex; justify-content:space-between; font-weight:700; font-size:0.9rem;">
                        <span>{z['icon']} {z['id']}</span>
                        <span>{cnt} Issue(s)</span>
                    </div>
                    <div style="font-size:0.75rem; opacity:0.85; margin-top:4px;">{z['desc']} • <b>{label}</b></div>
                </div>
                """, unsafe_allow_html=True)

    with col_form:
        st.subheader("File a Campus Complaint")
        with st.form("complaint_form", clear_on_submit=True):
            c_zone = st.selectbox("Campus Zone / Location *", [z["id"] for z in CAMPUS_ZONES])
            f1, f2 = st.columns(2)
            c_cat = f1.selectbox("Category", ["Wi-Fi / IT", "Infrastructure", "Cleanliness", "Hostel & Mess", "Lab Equipment", "Other"])
            c_prio = f2.selectbox("Priority Level", ["Medium", "High", "Low"])
            c_desc = st.text_area("Issue Description *", placeholder="Describe the issue clearly...")
            if st.form_submit_button("Submit Ticket to Help Desk", use_container_width=True, type="primary"):
                if c_desc.strip():
                    new_ticket = {
                        "id": f"CMP-{random.randint(1050, 9999)}",
                        "studentName": user["name"],
                        "zone": c_zone,
                        "category": c_cat,
                        "priority": c_prio,
                        "description": c_desc.strip(),
                        "status": "Open",
                        "remarks": "Awaiting help desk assignment.",
                        "timestamp": datetime.now().strftime("%b %d, %I:%M %p")
                    }
                    st.session_state.complaints.insert(0, new_ticket)
                    save_state()
                    st.toast(f"Ticket {new_ticket['id']} saved for {c_zone}!")
                    st.rerun()
                else:
                    st.error("Please enter an issue description.")

    st.divider()
    st.subheader("Campus Help Desk Ticket Database")
    fc1, fc2, fc3 = st.columns([1, 1, 2])
    status_filter = fc1.selectbox("Filter Status", ["ALL", "Open", "In Progress", "Resolved"])
    zone_filter = fc2.selectbox("Filter Zone", ["ALL"] + [z["id"] for z in CAMPUS_ZONES])
    search_q = fc3.text_input("Search tickets", placeholder="Search ID, student, description...")

    filtered_df = pd.DataFrame(st.session_state.complaints)
    if not filtered_df.empty:
        if status_filter != "ALL":
            filtered_df = filtered_df[filtered_df["status"] == status_filter]
        if zone_filter != "ALL":
            filtered_df = filtered_df[filtered_df["zone"] == zone_filter]
        if search_q.strip():
            mask = filtered_df.apply(lambda r: search_q.lower() in str(r.values).lower(), axis=1)
            filtered_df = filtered_df[mask]

    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

# -------------------- TAB 2: ADMISSION SEAT TRACKER --------------------
with tabs[1]:
    st.subheader("Real-Time College Admission Seat Tracker (2026–27)")
    sc1, sc2 = st.columns([2, 1])
    branch_search = sc1.text_input("Filter Branch", placeholder="Search CSE, AIML, ECE...")
    avail_mode = sc2.selectbox("Availability", ["All Branches", "Seats Available (>0)", "Fast Filling (<15 left)"])

    seat_cols = st.columns(3)
    idx_card = 0
    for s in st.session_state.seats:
        vacant = max(0, s["total"] - s["filled"])
        if branch_search and branch_search.lower() not in f"{s['code']} {s['name']}".lower():
            continue
        if avail_mode == "Seats Available (>0)" and vacant <= 0:
            continue
        if avail_mode == "Fast Filling (<15 left)" and not (0 < vacant < 15):
            continue

        pct = int((s["filled"] / s["total"]) * 100)
        with seat_cols[idx_card % 3]:
            with st.container(border=True):
                st.markdown(f"#### `{s['code']}` — {s['name']}")
                st.caption(f"Est. Cut-off: **{s['cutoff']}**")
                st.progress(pct / 100, text=f"Filled: {s['filled']}/{s['total']} ({pct}%)")
                if vacant == 0:
                    st.error("0 Seats Vacant (Full)")
                elif vacant < 15:
                    st.warning(f"Only {vacant} Seats Left!")
                else:
                    st.success(f"{vacant} Seats Vacant")
        idx_card += 1

# -------------------- TAB 3: PLACEMENT REQUIREMENTS --------------------
with tabs[2]:
    st.markdown("""
    <div class="campusly-banner">
        <h3 style="margin:0;">Placement Eligibility & Skill-Gap Checker</h3>
        <p style="margin:4px 0 0 0; font-size:0.9rem; opacity:0.9;">Enter your CGPA, active backlogs, and skills to check company eligibility and missing skills.</p>
    </div>
    """, unsafe_allow_html=True)

    p1, p2, p3 = st.columns([1, 1, 2.5])
    my_cgpa = p1.number_input("Your CGPA (0–10)", min_value=0.0, max_value=10.0, value=8.2, step=0.1)
    my_backlogs = p2.number_input("Active Backlogs", min_value=0, max_value=20, value=0, step=1)
    my_skills_raw = p3.text_input("Your Skills (comma-separated)", value="Python, SQL, Data Structures, React")
    my_skills = [sk.strip().lower() for sk in my_skills_raw.split(",") if sk.strip()]

    eligible_total = sum(1 for p in st.session_state.placements if my_cgpa >= p["minCgpa"] and my_backlogs <= p["maxBacklogs"])
    st.info(f"🎯 You are academically eligible for **{eligible_total} of {len(st.session_state.placements)}** upcoming drives.")

    p_cols = st.columns(2)
    for i, p in enumerate(st.session_state.placements):
        meets_cgpa = my_cgpa >= p["minCgpa"]
        meets_backlogs = my_backlogs <= p["maxBacklogs"]
        is_elig = meets_cgpa and meets_backlogs
        missing = [req for req in p["skills"] if not any(us in req.lower() or req.lower() in us for us in my_skills)]

        with p_cols[i % 2]:
            with st.container(border=True):
                h1, h2 = st.columns([3, 1.3])
                h1.markdown(f"#### {p['company']}\n**{p['role']}** • Drive: {p['date']}")
                if is_elig:
                    h2.success("✓ Eligible")
                else:
                    h2.error("✕ Not Met")

                st.markdown(f"**CTC:** `{p['package']}`  |  **Min CGPA:** `{p['minCgpa']}`  |  **Max Backlogs:** `{p['maxBacklogs']}`")
                st.markdown("**Required Skills:** " + ", ".join([f"`{s}`" for s in p["skills"]]))
                if not missing:
                    st.success("🎉 You possess 100% of the required skills!")
                else:
                    st.warning(f"**Skill Gap to Acquire:** {', '.join(missing)}")

# -------------------- TAB 4: CAMPUSLY AI ASSISTANT --------------------
with tabs[3]:
    st.subheader("✨ Campusly AI Assistant")
    st.caption("Ask live questions about campus hotspot zones, vacant admission seats, or placement requirements.")

    q_col1, q_col2, q_col3 = st.columns(3)
    if q_col1.button("🔥 Which zone is the top hotspot?", use_container_width=True):
        q_text = "Which campus zone has the most complaints?"
        st.session_state.chat_history.append({"role": "user", "content": q_text})
        st.session_state.chat_history.append({"role": "assistant", "content": generate_bot_reply(q_text)})
        st.rerun()
    if q_col2.button("🎓 Show vacant admission seats", use_container_width=True):
        q_text = "How many admission seats are available?"
        st.session_state.chat_history.append({"role": "user", "content": q_text})
        st.session_state.chat_history.append({"role": "assistant", "content": generate_bot_reply(q_text)})
        st.rerun()
    if q_col3.button("💼 Show placement skill requirements", use_container_width=True):
        q_text = "What skills are needed for upcoming placements?"
        st.session_state.chat_history.append({"role": "user", "content": q_text})
        st.session_state.chat_history.append({"role": "assistant", "content": generate_bot_reply(q_text)})
        st.rerun()

    main_chat_box = st.container(height=340)
    with main_chat_box:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    with st.form("tab_chat_form", clear_on_submit=True):
        in_col, btn_col = st.columns([5, 1])
        user_q = in_col.text_input("Message Campusly AI", placeholder="Type your question here...", label_visibility="collapsed")
        if btn_col.form_submit_button("Send", use_container_width=True, type="primary"):
            if user_q.strip():
                st.session_state.chat_history.append({"role": "user", "content": user_q.strip()})
                st.session_state.chat_history.append({"role": "assistant", "content": generate_bot_reply(user_q.strip())})
                st.rerun()

# -------------------- TAB 5: ADMIN CONTROL CENTER --------------------
if user["role"] == "admin":
    with tabs[4]:
        st.warning("🛡️ **Administrator Control Center** — All saved changes are persisted to the cloud database.")

        st.markdown("#### 1. Manage & Resolve Campus Complaints")
        for idx, c in enumerate(st.session_state.complaints):
            with st.container(border=True):
                ac1, ac2, ac3, ac4 = st.columns([1.5, 1.2, 2, 0.8])
                ac1.markdown(f"**{c['id']}** ({c['studentName']})\n\n📍 {c['zone']}")
                new_status = ac2.selectbox("Status", ["Open", "In Progress", "Resolved"], index=["Open", "In Progress", "Resolved"].index(c["status"]), key=f"st_{c['id']}")
                new_remark = ac3.text_input("Admin Remark", value=c["remarks"], key=f"rm_{c['id']}")
                if ac4.button("Save", key=f"sv_{c['id']}", use_container_width=True):
                    st.session_state.complaints[idx]["status"] = new_status
                    st.session_state.complaints[idx]["remarks"] = new_remark
                    save_state()
                    st.toast(f"Saved {c['id']}")
                    st.rerun()
                if ac4.button("Delete", key=f"dl_{c['id']}", use_container_width=True):
                    st.session_state.complaints.pop(idx)
                    save_state()
                    st.rerun()

        st.divider()
        adm_left, adm_right = st.columns(2, gap="large")

        with adm_left:
            st.markdown("#### 2. Edit Admission Seat Quotas")
            for idx, s in enumerate(st.session_state.seats):
                sc_a, sc_b, sc_c = st.columns([2, 1, 1])
                sc_a.markdown(f"**{s['code']}** (Cap: {s['total']})")
                new_filled = sc_b.number_input("Filled", min_value=0, max_value=s["total"], value=s["filled"], key=f"seat_{s['code']}", label_visibility="collapsed")
                if sc_c.button("Update", key=f"upd_seat_{s['code']}"):
                    st.session_state.seats[idx]["filled"] = new_filled
                    save_state()
                    st.toast(f"Updated {s['code']} seats")
                    st.rerun()

            st.divider()
            st.markdown("#### 4. Change Admin Control Password")
            with st.form("change_admin_pwd_form", clear_on_submit=True):
                curr_pwd = st.text_input("Current Admin Password", type="password")
                new_pwd = st.text_input("New Admin Password", type="password")
                confirm_pwd = st.text_input("Confirm New Admin Password", type="password")
                if st.form_submit_button("Update Admin Password 🔒", use_container_width=True, type="primary"):
                    if curr_pwd != st.session_state.admin_password:
                        st.error("Current password is incorrect.")
                    elif len(new_pwd.strip()) < 4:
                        st.error("New password must be at least 4 characters.")
                    elif new_pwd != confirm_pwd:
                        st.error("New password and confirmation do not match.")
                    else:
                        st.session_state.admin_password = new_pwd.strip()
                        save_state()
                        st.success("Admin password updated & saved permanently!")

        with adm_right:
            st.markdown("#### 3. Manage Placement Drives")
            with st.form("add_drive_form", clear_on_submit=True):
                nc1, nc2 = st.columns(2)
                comp_name = nc1.text_input("Company Name")
                comp_role = nc2.text_input("Role")
                nc3, nc4, nc5 = st.columns(3)
                comp_cgpa = nc3.number_input("Min CGPA", 0.0, 10.0, 7.5, 0.1)
                comp_back = nc4.number_input("Max Backlogs", 0, 10, 0)
                comp_pkg = nc5.text_input("CTC (e.g. 10 LPA)")
                comp_skills = st.text_input("Required Skills (comma-separated)")
                if st.form_submit_button("+ Add Drive", type="primary", use_container_width=True):
                    if comp_name and comp_role:
                        st.session_state.placements.insert(0, {
                            "id": f"PLC-{random.randint(100, 999)}",
                            "company": comp_name,
                            "role": comp_role,
                            "package": comp_pkg or "TBD",
                            "date": "Upcoming Drive",
                            "minCgpa": comp_cgpa,
                            "maxBacklogs": comp_back,
                            "skills": [x.strip() for x in comp_skills.split(",") if x.strip()] or ["Problem Solving"]
                        })
                        save_state()
                        st.rerun()

            st.write("")
            for p_idx, p in enumerate(st.session_state.placements):
                pc1, pc2 = st.columns([3.5, 1])
                pc1.markdown(f"**{p['company']}** ({p['package']}) — Min CGPA: {p['minCgpa']}")
                if pc2.button("Remove", key=f"del_plc_{p['id']}", use_container_width=True):
                    st.session_state.placements.pop(p_idx)
                    save_state()
                    st.rerun()
