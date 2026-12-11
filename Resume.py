import csv
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Vedant Mahajan - Portfolio",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SUBMISSIONS_FILE = "contact_submissions.csv"
RESUME_PDF_PATH = "resume.pdf"

# --- 3D Glassmorphism Theme & Layout CSS ---
st.markdown(
    """
    <style>
        /* Cosmic Mesh Canvas so Glassmorphism pops */
        .stApp {
            background:
                radial-gradient(circle at 15% 15%, rgba(102, 126, 234, 0.28) 0%, transparent 42%),
                radial-gradient(circle at 85% 25%, rgba(118, 75, 162, 0.28) 0%, transparent 45%),
                radial-gradient(circle at 50% 85%, rgba(56, 189, 248, 0.16) 0%, transparent 50%),
                linear-gradient(160deg, #090d16 0%, #111827 50%, #0b0f19 100%) !important;
            color: #f1f5f9 !important;
        }

        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1150px;
        }

        /* Keep Header + Hamburger Menu on 1 horizontal row on mobile */
        div[data-testid="stHorizontalBlock"]:has(.nav-brand-anchor) {
            flex-wrap: nowrap !important;
            align-items: center !important;
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-top: 1px solid rgba(255, 255, 255, 0.28);
            border-radius: 16px;
            padding: 0.65rem 1.2rem;
            box-shadow:
                0 10px 30px rgba(0, 0, 0, 0.35),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
            margin-bottom: 1.5rem;
        }
        div[data-testid="stHorizontalBlock"]:has(.nav-brand-anchor) > div:first-child {
            flex: 1 1 auto !important;
            min-width: 0 !important;
        }
        div[data-testid="stHorizontalBlock"]:has(.nav-brand-anchor) > div:last-child {
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: fit-content !important;
        }

        /* 3D Glass Hero Card */
        .glass-hero {
            position: relative;
            background: linear-gradient(
                135deg,
                rgba(255, 255, 255, 0.12) 0%,
                rgba(255, 255, 255, 0.04) 100%
            );
            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);
            border-radius: 24px;
            padding: 3.5rem 2.2rem;
            text-align: center;
            margin-bottom: 1.6rem;
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-top: 1.5px solid rgba(255, 255, 255, 0.35);
            border-left: 1.5px solid rgba(255, 255, 255, 0.25);
            box-shadow:
                0 25px 50px -12px rgba(0, 0, 0, 0.55),
                0 0 40px rgba(102, 126, 234, 0.18),
                inset 0 1px 1px rgba(255, 255, 255, 0.3);
            transition: transform 0.35s ease, box-shadow 0.35s ease;
        }
        .glass-hero:hover {
            transform: translateY(-4px);
            box-shadow:
                0 32px 60px -12px rgba(0, 0, 0, 0.65),
                0 0 55px rgba(118, 75, 162, 0.28),
                inset 0 1px 1px rgba(255, 255, 255, 0.4);
        }
        .glass-hero h1 {
            color: #ffffff !important;
            font-size: 3.1rem;
            font-weight: 800;
            letter-spacing: -0.5px;
            margin-bottom: 0.4rem;
            text-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-block;
            padding: 0.35rem 1.1rem;
            border-radius: 999px;
            background: rgba(102, 126, 234, 0.22);
            border: 1px solid rgba(165, 180, 252, 0.35);
            color: #c7d2fe;
            font-size: 1.05rem;
            font-weight: 600;
            margin-bottom: 1.1rem;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.2);
        }
        .hero-desc {
            max-width: 700px;
            margin: 0 auto;
            font-size: 1.05rem;
            color: #cbd5e1;
            line-height: 1.7;
        }

        /* Section Headings */
        .section-heading {
            font-size: 2rem;
            font-weight: 800;
            margin: 2.5rem 0 1.3rem 0;
            background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 55%, #c084fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: -0.3px;
        }

        /* Generic 3D Glass Card */
        .glass-card {
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-radius: 20px;
            padding: 1.6rem;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-top: 1px solid rgba(255, 255, 255, 0.28);
            border-left: 1px solid rgba(255, 255, 255, 0.2);
            box-shadow:
                0 16px 36px rgba(0, 0, 0, 0.38),
                inset 0 1px 0 rgba(255, 255, 255, 0.22);
            transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
            height: 100%;
        }
        .glass-card:hover {
            transform: translateY(-6px);
            border-color: rgba(165, 180, 252, 0.45);
            box-shadow:
                0 24px 48px rgba(0, 0, 0, 0.5),
                0 0 28px rgba(102, 126, 234, 0.22),
                inset 0 1px 0 rgba(255, 255, 255, 0.35);
        }
        .glass-card h4 {
            color: #ffffff !important;
            margin-bottom: 0.8rem;
            font-weight: 700;
        }

        /* 3D Glass Stat Pill */
        .glass-stat {
            background: linear-gradient(145deg, rgba(255,255,255,0.09), rgba(255,255,255,0.03));
            backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-top: 1px solid rgba(255, 255, 255, 0.28);
            border-radius: 16px;
            padding: 1.1rem 0.8rem;
            text-align: center;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.3);
            transition: transform 0.25s ease;
        }
        .glass-stat:hover {
            transform: translateY(-4px);
        }
        .stat-num {
            font-size: 1.9rem;
            font-weight: 800;
            background: linear-gradient(135deg, #818cf8, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-lbl {
            color: #cbd5e1;
            font-size: 0.88rem;
            margin-top: 0.2rem;
        }

        /* 3D Glass Experience Timeline Card */
        .glass-exp {
            background: rgba(255, 255, 255, 0.055);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-radius: 18px;
            padding: 1.5rem 1.8rem;
            margin-bottom: 1.25rem;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-left: 4px solid #818cf8;
            border-top: 1px solid rgba(255, 255, 255, 0.25);
            box-shadow:
                0 14px 32px rgba(0, 0, 0, 0.35),
                inset 0 1px 0 rgba(255, 255, 255, 0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .glass-exp:hover {
            transform: translateY(-4px);
            box-shadow:
                0 20px 42px rgba(0, 0, 0, 0.45),
                0 0 24px rgba(129, 140, 248, 0.18);
        }
        .exp-date {
            color: #a5b4fc;
            font-weight: 700;
            font-size: 0.88rem;
            letter-spacing: 0.4px;
        }
        .exp-role {
            font-size: 1.3rem;
            font-weight: 700;
            color: #ffffff;
            margin: 0.25rem 0;
        }
        .exp-company {
            color: #94a3b8;
            font-weight: 500;
            margin-bottom: 0.65rem;
        }

        /* Project Banner & Glass Tags */
        .proj-banner {
            background: linear-gradient(
                135deg,
                rgba(102, 126, 234, 0.45) 0%,
                rgba(118, 75, 162, 0.45) 100%
            );
            border-bottom: 1px solid rgba(255, 255, 255, 0.15);
            color: white;
            font-size: 2.8rem;
            text-align: center;
            padding: 1.5rem;
            text-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
        }
        .tag-pill {
            display: inline-block;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.18);
            color: #c7d2fe;
            padding: 0.24rem 0.7rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin: 0.18rem 0.25rem 0.18rem 0;
        }

        /* Contact Glass Panel */
        .glass-contact {
            background: linear-gradient(
                145deg,
                rgba(102, 126, 234, 0.24) 0%,
                rgba(118, 75, 162, 0.24) 100%
            );
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-top: 1.5px solid rgba(255, 255, 255, 0.32);
            border-radius: 20px;
            padding: 2rem;
            box-shadow:
                0 18px 40px rgba(0, 0, 0, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.25);
        }
        .glass-contact h3, .glass-contact p {
            color: #ffffff !important;
        }

        /* Glassify Native Streamlit Buttons, Forms & Inputs */
        .stButton > button, .stDownloadButton > button, div[data-testid="stPopover"] > button {
            background: rgba(255, 255, 255, 0.08) !important;
            backdrop-filter: blur(14px) !important;
            border: 1px solid rgba(255, 255, 255, 0.2) !important;
            border-top: 1px solid rgba(255, 255, 255, 0.35) !important;
            color: #ffffff !important;
            border-radius: 12px !important;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.28) !important;
            transition: all 0.25s ease !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover, div[data-testid="stPopover"] > button:hover {
            transform: translateY(-2px) !important;
            background: rgba(102, 126, 234, 0.32) !important;
            border-color: rgba(165, 180, 252, 0.55) !important;
            box-shadow: 0 12px 26px rgba(102, 126, 234, 0.35) !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.75), rgba(118, 75, 162, 0.75)) !important;
            border: 1px solid rgba(255, 255, 255, 0.35) !important;
        }

        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.055) !important;
            backdrop-filter: blur(18px) !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            border-top: 1px solid rgba(255, 255, 255, 0.28) !important;
            border-radius: 20px !important;
            padding: 1.6rem !important;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38) !important;
        }

        .stTextInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
            background: rgba(15, 23, 42, 0.55) !important;
            color: #f8fafc !important;
            border: 1px solid rgba(255, 255, 255, 0.16) !important;
            border-radius: 10px !important;
        }

        /* Progress Bar Styling */
        .stProgress > div > div > div > div {
            background: linear-gradient(90deg, #667eea 0%, #c084fc 100%) !important;
        }

        /* Glass Footer */
        .glass-footer {
            margin-top: 3rem;
            padding: 1.5rem;
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-top: 1px solid rgba(255, 255, 255, 0.22);
            color: #cbd5e1;
            border-radius: 16px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Portfolio Data ---
SKILLS_DATA = {
    "Frontend Development": [("HTML", 90), ("JavaScript", 80), ("CSS/SCSS", 85)],
    "Backend Development": [("SQL", 88), ("Python", 80), ("MongoDB", 75)],
    "Design & Tools": [("Visual Studio", 82), ("Figma", 85), ("Git", 90)],
    "QA Testing": [("Manual", 90), ("Automation", 85), ("QA Selenium", 70)],
}

EXPERIENCE_DATA = [
    {
        "period": "May 2024 - Aug 2024",
        "role": "Data Analyst",
        "company": "Elite Tech Solutions Delhi",
        "summary": (
            "Analyzed large datasets to identify trends and patterns for business decision-making. "
            "Created comprehensive reports and visualizations using Excel and SQL queries. "
            "Collaborated with cross-functional teams to provide data-driven insights and "
            "recommendations, contributing to improved operational efficiency by 25%."
        ),
    },
    {
        "period": "Sep 2024 - Mar 2025",
        "role": "Software Tester",
        "company": "Codetech IT Solutions Hyderabad",
        "summary": (
            "Executed comprehensive manual and automated testing for web applications. Performed "
            "functional, regression, and user acceptance testing to ensure software quality. "
            "Created detailed test cases and bug reports, collaborated with development teams to "
            "resolve issues, and contributed to improving overall product reliability by 35%."
        ),
    },
    {
        "period": "Apr 2025 - Present",
        "role": "Application Support",
        "company": "Bajaj Finserv Pune",
        "summary": (
            "Providing technical support for enterprise applications and resolving user issues. "
            "Monitoring system performance, troubleshooting application errors, and ensuring optimal "
            "system uptime. Collaborating with development teams to identify and fix bugs, managing "
            "incident tickets, and maintaining detailed documentation of solutions and processes."
        ),
    },
]

PROJECTS_DATA = [
    {
        "icon": "🛒",
        "title": "E-Commerce Platform",
        "desc": (
            "A full-featured e-commerce solution with payment integration, inventory management, "
            "and real-time analytics. Built for scalability and performance."
        ),
        "tags": ["React", "Node.js", "MongoDB", "Stripe"],
        "demo": "#",
        "repo": "#",
    },
    {
        "icon": "💊",
        "title": "Online Medical Shop",
        "desc": (
            "A comprehensive online pharmacy platform with medicine catalog, prescription upload, "
            "order management, and secure payment integration. Features include medicine search, "
            "dosage information, and home delivery tracking."
        ),
        "tags": ["HTML", "CSS", "SQL", "PHP"],
        "demo": "#",
        "repo": "#",
    },
    {
        "icon": "🎨",
        "title": "Design Portfolio Site",
        "desc": (
            "A stunning portfolio website for a creative agency featuring smooth animations, "
            "interactive galleries, and optimized performance."
        ),
        "tags": ["HTML5", "CSS3", "JavaScript", "GSAP"],
        "demo": "#",
        "repo": "#",
    },
]


# --- Backend Helpers ---
def get_resume_file():
    if os.path.exists(RESUME_PDF_PATH):
        with open(RESUME_PDF_PATH, "rb") as f:
            return f.read(), "Vedant_Mahajan_Resume.pdf", "application/pdf"

    fallback_resume = (
        "VEDANT MAHAJAN\n"
        "Developer & Designer | Pune, India\n"
        "Email: vedantmahajan1508@gmail.com | Phone: +91 9011985318\n"
        "LinkedIn: linkedin.com/in/vedant-mahajan-b18235354\n\n"
        "EXPERIENCE\n"
        "- Application Support | Bajaj Finserv Pune (Apr 2025 - Present)\n"
        "- Software Tester | Codetech IT Solutions Hyderabad (Sep 2024 - Mar 2025)\n"
        "- Data Analyst | Elite Tech Solutions Delhi (May 2024 - Aug 2024)\n\n"
        "SKILLS\n"
        "- Frontend: HTML, CSS/SCSS, JavaScript\n"
        "- Backend & Data: Python, SQL, MongoDB\n"
        "- QA & Tools: Manual & Automation Testing, Selenium, Figma, Git, Visual Studio\n"
    )
    return fallback_resume.encode("utf-8"), "Vedant_Mahajan_Resume.txt", "text/plain"


def save_submission_to_csv(name: str, email: str, subject: str, message: str):
    file_exists = os.path.isfile(SUBMISSIONS_FILE)
    with open(SUBMISSIONS_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Name", "Email", "Subject", "Message"])
        writer.writerow(
            [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                name.strip(),
                email.strip(),
                subject.strip() or "(No Subject)",
                message.strip(),
            ]
        )


def send_email_notification(name: str, email: str, subject: str, message: str) -> bool:
    if "SMTP_EMAIL" not in st.secrets or "SMTP_APP_PASSWORD" not in st.secrets:
        return False

    sender = st.secrets["SMTP_EMAIL"]
    app_password = st.secrets["SMTP_APP_PASSWORD"]
    recipient = st.secrets.get("RECIPIENT_EMAIL", sender)

    msg = EmailMessage()
    msg["Subject"] = f"Portfolio Contact: {subject or 'New Message'} — from {name}"
    msg["From"] = sender
    msg["To"] = recipient
    msg["Reply-To"] = email
    msg.set_content(
        f"Name: {name}\nEmail: {email}\nSubject: {subject}\n\nMessage:\n{message}"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)
    return True


# --- Glass Navbar with Hamburger Menu ---
nav_options = ["Home", "About", "Skills", "Experience", "Projects", "Contact"]
if "active_section" not in st.session_state:
    st.session_state.active_section = "Home"

header_left, header_right = st.columns([5, 1])

with header_left:
    st.markdown(
        '<div class="nav-brand-anchor" style="font-size:1.35rem;font-weight:800;'
        'background:linear-gradient(90deg,#ffffff 0%,#a5b4fc 60%,#c084fc 100%);'
        '-webkit-background-clip:text;-webkit-text-fill-color:transparent;">'
        'VEDANT MAHAJAN</div>',
        unsafe_allow_html=True,
    )

with header_right:
    with st.popover("☰", use_container_width=False):
        for section in nav_options:
            is_current = st.session_state.active_section == section
            if st.button(
                section,
                key=f"nav_{section}",
                type="primary" if is_current else "secondary",
                use_container_width=True,
            ):
                st.session_state.active_section = section
                st.rerun()


# --- UI Sections ---
def render_hero():
    st.markdown(
        """
        <div class="glass-hero">
            <h1>Vedant Mahajan</h1>
            <div class="hero-badge">✦ Developer &amp; Designer ✦</div>
            <p class="hero-desc">
                Passionate about creating beautiful, functional, and user-centered digital experiences.
                I specialize in modern web technologies and love bringing ideas to life through code.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    resume_bytes, resume_filename, resume_mime = get_resume_file()
    _, c1, c2, c3, _ = st.columns([1.2, 1.5, 1.5, 1.7, 1.2])
    with c1:
        if st.button("View My Work", type="primary", use_container_width=True):
            st.session_state.active_section = "Projects"
            st.rerun()
    with c2:
        if st.button("Get In Touch", use_container_width=True):
            st.session_state.active_section = "Contact"
            st.rerun()
    with c3:
        st.download_button(
            label="📄 Download Resume",
            data=resume_bytes,
            file_name=resume_filename,
            mime=resume_mime,
            use_container_width=True,
        )


def render_about():
    st.markdown('<div class="section-heading">About Me</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 2.2], gap="large")

    with left:
        if os.path.exists("profile-photo.jpg"):
            st.image("profile-photo.jpg", caption="Vedant Mahajan", use_container_width=True)
        else:
            st.markdown(
                """
                <div style="width:190px;height:190px;border-radius:50%;margin:0 auto;
                            background:linear-gradient(135deg,rgba(102,126,234,0.55),rgba(118,75,162,0.55));
                            backdrop-filter:blur(16px);
                            border:2px solid rgba(255,255,255,0.35);
                            box-shadow:0 20px 40px rgba(0,0,0,0.45), inset 0 2px 6px rgba(255,255,255,0.4);
                            display:flex;align-items:center;justify-content:center;
                            color:white;font-size:3.2rem;font-weight:800;">
                    VM
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right:
        st.markdown(
            """
            <div class="glass-card" style="margin-bottom:1.2rem;">
                <p style="color:#e2e8f0;line-height:1.75;margin-bottom:0.8rem;">
                    Hello! I'm Vedant, a passionate developer with over 1 year of experience in creating
                    digital solutions that make a difference. I enjoy turning complex problems into simple,
                    beautiful, and intuitive solutions.
                </p>
                <p style="color:#e2e8f0;line-height:1.75;margin-bottom:0.8rem;">
                    When I'm not coding, you can find me exploring new technologies, contributing to
                    open-source projects, or sharing my knowledge through blog posts and mentoring.
                    I believe in continuous learning and staying up-to-date with the latest industry trends.
                </p>
                <p style="color:#e2e8f0;line-height:1.75;margin-bottom:0;">
                    My goal is to create impactful applications that solve real-world problems while
                    delivering exceptional user experiences.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        s1, s2, s3 = st.columns(3)
        for col, num, lbl in [
            (s1, "3+", "Projects Completed"),
            (s2, "1+", "Years Experience"),
            (s3, "7+", "Happy Clients"),
        ]:
            with col:
                st.markdown(
                    f'<div class="glass-stat"><div class="stat-num">{num}</div>'
                    f'<div class="stat-lbl">{lbl}</div></div>',
                    unsafe_allow_html=True,
                )


def render_skills():
    st.markdown('<div class="section-heading">Skills &amp; Expertise</div>', unsafe_allow_html=True)
    categories = list(SKILLS_DATA.items())
    row1 = st.columns(2, gap="large")
    row2 = st.columns(2, gap="large")
    grid_cols = [row1[0], row1[1], row2[0], row2[1]]

    for col, (category, items) in zip(grid_cols, categories):
        with col:
            st.markdown(f'<div class="glass-card"><h4>{category}</h4>', unsafe_allow_html=True)
            for skill_name, pct in items:
                st.markdown(f"**{skill_name}** — `{pct}%`")
                st.progress(pct / 100.0)
            st.markdown("</div>", unsafe_allow_html=True)


def render_experience():
    st.markdown('<div class="section-heading">Experience</div>', unsafe_allow_html=True)
    for exp in EXPERIENCE_DATA:
        st.markdown(
            f"""
            <div class="glass-exp">
                <div class="exp-date">{exp["period"]}</div>
                <div class="exp-role">{exp["role"]}</div>
                <div class="exp-company">{exp["company"]}</div>
                <p style="margin-bottom:0;color:#cbd5e1;line-height:1.65;">{exp["summary"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_projects():
    st.markdown('<div class="section-heading">Featured Projects</div>', unsafe_allow_html=True)

    all_tags = sorted({tag for p in PROJECTS_DATA for tag in p["tags"]})
    selected_tag = st.selectbox("Filter projects by technology", ["All"] + all_tags)

    filtered = (
        PROJECTS_DATA
        if selected_tag == "All"
        else [p for p in PROJECTS_DATA if selected_tag in p["tags"]]
    )

    p_cols = st.columns(len(filtered) if filtered else 1, gap="large")
    for col, proj in zip(p_cols, filtered):
        with col:
            tags_html = "".join(f'<span class="tag-pill">{t}</span>' for t in proj["tags"])
            st.markdown(
                f"""
                <div class="glass-card" style="padding:0;overflow:hidden;">
                    <div class="proj-banner">{proj["icon"]}</div>
                    <div style="padding:1.5rem;">
                        <h4>{proj["title"]}</h4>
                        <p style="color:#cbd5e1;font-size:0.95rem;line-height:1.6;">{proj["desc"]}</p>
                        <div style="margin-bottom:1.1rem;">{tags_html}</div>
                        <a href="{proj["demo"]}" style="color:#a5b4fc;margin-right:1.2rem;font-weight:600;text-decoration:none;">Live Demo ↗</a>
                        <a href="{proj["repo"]}" style="color:#c084fc;font-weight:600;text-decoration:none;">GitHub ↗</a>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_contact():
    st.markdown('<div class="section-heading">Get In Touch</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1.2], gap="large")

    with left:
        st.markdown(
            """
            <div class="glass-contact">
                <h3 style="margin-bottom:1.2rem;">Let's Work Together</h3>
                <p><strong>📧 Email:</strong> vedantmahajan1508@gmail.com</p>
                <p><strong>📱 Phone:</strong> +91 9011985318</p>
                <p><strong>📍 Location:</strong> Pune</p>
                <p><strong>💼 LinkedIn:</strong> linkedin.com/in/vedant-mahajan-b18235354</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.form("contact_form", clear_on_submit=True):
            name = st.text_input("Name *")
            email = st.text_input("Email *")
            subject = st.text_input("Subject")
            message = st.text_area("Message *", height=120)
            submitted = st.form_submit_button(
                "Send Message", type="primary", use_container_width=True
            )

            if submitted:
                if not name.strip() or not email.strip() or not message.strip():
                    st.error("Please fill in all required fields.")
                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")
                else:
                    save_submission_to_csv(name, email, subject, message)
                    try:
                        emailed = send_email_notification(name, email, subject, message)
                        if emailed:
                            st.success("Message sent to Vedant's email and saved!")
                        else:
                            st.success("Thank you for your message! Saved to Vedant's inbox.")
                    except Exception as e:
                        st.warning(f"Message saved locally, though email delivery failed: {e}")

    with st.expander("🔒 Admin: View Saved Contact Messages"):
        admin_pass = st.text_input("Admin Password", type="password", key="admin_pwd")
        expected_pass = st.secrets.get("ADMIN_PASSWORD", "vedant123")
        if admin_pass == expected_pass:
            if os.path.exists(SUBMISSIONS_FILE):
                df = pd.read_csv(SUBMISSIONS_FILE)
                st.dataframe(df, use_container_width=True)
                st.download_button(
                    "Download Messages CSV",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="contact_submissions.csv",
                    mime="text/csv",
                )
            else:
                st.info("No messages submitted yet.")
        elif admin_pass:
            st.error("Incorrect password.")


# --- Main View Router ---
active = st.session_state.active_section

if active == "Home":
    render_hero()
    render_about()
    render_skills()
    render_experience()
    render_projects()
    render_contact()
elif active == "About":
    render_about()
elif active == "Skills":
    render_skills()
elif active == "Experience":
    render_experience()
elif active == "Projects":
    render_projects()
elif active == "Contact":
    render_contact()

# --- Glass Footer ---
st.markdown(
    """
    <div class="glass-footer">
        <div style="margin-bottom:0.5rem;">📧 Email &nbsp;|&nbsp; 💼 LinkedIn &nbsp;|&nbsp; 🐙 GitHub &nbsp;|&nbsp; 🐦 Twitter</div>
        <div>&copy; 2025 Vedant Mahajan. All rights reserved.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
