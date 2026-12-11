import csv
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Vedant Mahajan — Executive Portfolio",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SUBMISSIONS_FILE = "contact_submissions.csv"
RESUME_PDF_PATH = "resume.pdf"

# --- Office / Corporate Workspace CSS ---
st.markdown(
    """
    <style>
        .stApp {
            background-color: #f4f6f9 !important;
            color: #0f172a !important;
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
        }

        .main .block-container {
            padding-top: 1.4rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }

        /* Keep Office Top Bar + Hamburger Popover on 1 row on mobile */
        div[data-testid="stHorizontalBlock"]:has(.office-topbar-anchor) {
            flex-wrap: nowrap !important;
            align-items: center !important;
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            padding: 0.65rem 1.15rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            margin-bottom: 1.4rem;
        }
        div[data-testid="stHorizontalBlock"]:has(.office-topbar-anchor) > div:first-child {
            flex: 1 1 auto !important;
            min-width: 0 !important;
        }
        div[data-testid="stHorizontalBlock"]:has(.office-topbar-anchor) > div:last-child {
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: fit-content !important;
        }

        /* Executive Header Banner */
        .office-hero {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-top: 4px solid #1e3a8a;
            border-radius: 10px;
            padding: 2.2rem 2rem;
            margin-bottom: 1.3rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
        }
        .office-eyebrow {
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #1e3a8a;
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 0.22rem 0.65rem;
            border-radius: 4px;
            margin-bottom: 0.7rem;
        }
        .office-hero h1 {
            color: #0f172a !important;
            font-size: 2.35rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin: 0 0 0.35rem 0;
        }
        .office-role {
            font-size: 1.1rem;
            font-weight: 600;
            color: #334155;
            margin-bottom: 0.85rem;
        }
        .office-summary {
            color: #475569;
            font-size: 1rem;
            line-height: 1.65;
            max-width: 820px;
            margin: 0;
        }

        /* Section Header Bar */
        .office-section-title {
            font-size: 1.25rem;
            font-weight: 700;
            color: #0f172a;
            border-bottom: 2px solid #cbd5e1;
            padding-bottom: 0.45rem;
            margin: 2.2rem 0 1.2rem 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        /* Structured Office Cards */
        .office-card {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            padding: 1.35rem 1.45rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            height: 100%;
        }
        .office-card h4 {
            color: #0f172a !important;
            font-size: 1.05rem;
            font-weight: 700;
            margin: 0 0 0.85rem 0;
            padding-bottom: 0.45rem;
            border-bottom: 1px solid #e2e8f0;
        }

        /* KPI / Metric Box */
        .office-kpi {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-left: 4px solid #1e3a8a;
            border-radius: 8px;
            padding: 1rem 1.1rem;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #1e3a8a;
            line-height: 1.2;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #475569;
            margin-top: 0.2rem;
        }

        /* Experience Ledger Row */
        .office-exp-item {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-left: 4px solid #2563eb;
            border-radius: 8px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .office-exp-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.5rem;
            margin-bottom: 0.35rem;
        }
        .office-exp-role {
            font-size: 1.12rem;
            font-weight: 700;
            color: #0f172a;
        }
        .office-exp-period {
            font-size: 0.82rem;
            font-weight: 700;
            color: #1e3a8a;
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 0.18rem 0.6rem;
            border-radius: 4px;
        }
        .office-exp-org {
            font-size: 0.92rem;
            font-weight: 600;
            color: #475569;
            margin-bottom: 0.65rem;
        }

        /* Project Spec Card & Badges */
        .office-proj-top {
            background: #f8fafc;
            border-bottom: 1px solid #e2e8f0;
            padding: 0.9rem 1.25rem;
            font-weight: 700;
            color: #0f172a;
            font-size: 1.05rem;
            border-radius: 8px 8px 0 0;
        }
        .office-badge {
            display: inline-block;
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            color: #334155;
            font-size: 0.76rem;
            font-weight: 600;
            padding: 0.15rem 0.55rem;
            border-radius: 4px;
            margin: 0.15rem 0.2rem 0.15rem 0;
        }

        /* Contact Directory Panel */
        .office-directory {
            background: #0f172a;
            color: #f8fafc;
            border: 1px solid #1e293b;
            border-radius: 8px;
            padding: 1.5rem;
        }
        .office-directory h3, .office-directory p, .office-directory strong {
            color: #f8fafc !important;
        }

        /* Clean Office Buttons & Form */
        .stButton > button, .stDownloadButton > button, div[data-testid="stPopover"] > button {
            background: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05) !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover, div[data-testid="stPopover"] > button:hover {
            background: #f1f5f9 !important;
            border-color: #94a3b8 !important;
        }
        .stButton > button[kind="primary"] {
            background: #1e3a8a !important;
            color: #ffffff !important;
            border-color: #1e3a8a !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: #1d4ed8 !important;
        }

        div[data-testid="stForm"] {
            background: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 8px !important;
            padding: 1.35rem !important;
        }

        .stProgress > div > div > div > div {
            background-color: #1e3a8a !important;
        }

        /* Office Footer */
        .office-footer {
            margin-top: 2.5rem;
            padding: 1rem 1.25rem;
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            color: #475569;
            font-size: 0.88rem;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: 0.75rem;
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


# --- Office Top Navigation Bar with Hamburger Popover ---
nav_options = ["Home", "About", "Skills", "Experience", "Projects", "Contact"]
if "active_section" not in st.session_state:
    st.session_state.active_section = "Home"

header_left, header_right = st.columns([6, 1])

with header_left:
    st.markdown(
        f'<div class="office-topbar-anchor" style="font-size:1.1rem;font-weight:800;color:#0f172a;">'
        f'🏢 VEDANT MAHAJAN &nbsp;<span style="font-size:0.8rem;font-weight:600;color:#64748b;">'
        f'/ {st.session_state.active_section}</span></div>',
        unsafe_allow_html=True,
    )

with header_right:
    with st.popover("☰ Menu", use_container_width=False):
        st.caption("WORKSPACE SECTIONS")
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
        <div class="office-hero">
            <div class="office-eyebrow">Profile &amp; Operations Overview · Pune, India</div>
            <h1>Vedant Mahajan</h1>
            <div class="office-role">Developer &amp; Designer · Application Support · QA &amp; Data</div>
            <p class="office-summary">
                Passionate about creating reliable, functional, and user-centered digital solutions.
                Experienced across web interfaces, data reporting, quality assurance, and enterprise
                application support.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    resume_bytes, resume_filename, resume_mime = get_resume_file()
    c1, c2, c3, _ = st.columns([1.4, 1.4, 1.7, 3.5])
    with c1:
        if st.button("View Projects", type="primary", use_container_width=True):
            st.session_state.active_section = "Projects"
            st.rerun()
    with c2:
        if st.button("Contact Desk", use_container_width=True):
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
    st.markdown('<div class="office-section-title">About &amp; Key Metrics</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 2.3], gap="large")

    with left:
        st.markdown('<div class="office-card" style="text-align:center;">', unsafe_allow_html=True)
        if os.path.exists("profile-photo.jpg"):
            st.image("profile-photo.jpg", caption="Vedant Mahajan", use_container_width=True)
        else:
            st.markdown(
                """
                <div style="width:130px;height:130px;border-radius:10px;margin:0 auto 0.9rem auto;
                            background:#1e3a8a;display:flex;align-items:center;justify-content:center;
                            color:#ffffff;font-size:2.4rem;font-weight:800;">
                    VM
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown(
            """
            <div style="font-weight:700;color:#0f172a;">Vedant Mahajan</div>
            <div style="font-size:0.85rem;color:#64748b;">Pune, Maharashtra</div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown(
            """
            <div class="office-card" style="margin-bottom:1rem;">
                <p style="color:#334155;line-height:1.7;margin-bottom:0.75rem;">
                    Hello! I'm Vedant, a developer with over 1 year of hands-on experience building
                    practical digital solutions and supporting business workflows. I focus on turning
                    complex operational requirements into clear, maintainable software.
                </p>
                <p style="color:#334155;line-height:1.7;margin-bottom:0.75rem;">
                    Outside daily work, I explore new tools, contribute to projects, and document
                    practical learnings so teams can move faster with fewer errors.
                </p>
                <p style="color:#334155;line-height:1.7;margin-bottom:0;">
                    My goal is to deliver dependable applications and smooth user experiences across
                    every stage of the product lifecycle.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        k1, k2, k3 = st.columns(3)
        for col, val, lbl in [
            (k1, "3+", "Projects Delivered"),
            (k2, "1+", "Years Experience"),
            (k3, "7+", "Clients / Stakeholders"),
        ]:
            with col:
                st.markdown(
                    f'<div class="office-kpi"><div class="kpi-value">{val}</div>'
                    f'<div class="kpi-label">{lbl}</div></div>',
                    unsafe_allow_html=True,
                )


def render_skills():
    st.markdown('<div class="office-section-title">Skills &amp; Competency Matrix</div>', unsafe_allow_html=True)
    categories = list(SKILLS_DATA.items())
    row1 = st.columns(2, gap="large")
    row2 = st.columns(2, gap="large")
    grid_cols = [row1[0], row1[1], row2[0], row2[1]]

    for col, (category, items) in zip(grid_cols, categories):
        with col:
            st.markdown(f'<div class="office-card"><h4>{category}</h4>', unsafe_allow_html=True)
            for skill_name, pct in items:
                st.markdown(f"**{skill_name}** — `{pct}%`")
                st.progress(pct / 100.0)
            st.markdown("</div>", unsafe_allow_html=True)


def render_experience():
    st.markdown('<div class="office-section-title">Work Experience &amp; Tenure</div>', unsafe_allow_html=True)
    for exp in EXPERIENCE_DATA:
        st.markdown(
            f"""
            <div class="office-exp-item">
                <div class="office-exp-header">
                    <div class="office-exp-role">{exp["role"]}</div>
                    <div class="office-exp-period">{exp["period"]}</div>
                </div>
                <div class="office-exp-org">{exp["company"]}</div>
                <p style="margin-bottom:0;color:#334155;line-height:1.65;">{exp["summary"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_projects():
    st.markdown('<div class="office-section-title">Project Deliverables</div>', unsafe_allow_html=True)

    all_tags = sorted({tag for p in PROJECTS_DATA for tag in p["tags"]})
    selected_tag = st.selectbox("Filter by stack / tag", ["All"] + all_tags)

    filtered = (
        PROJECTS_DATA
        if selected_tag == "All"
        else [p for p in PROJECTS_DATA if selected_tag in p["tags"]]
    )

    p_cols = st.columns(len(filtered) if filtered else 1, gap="large")
    for col, proj in zip(p_cols, filtered):
        with col:
            tags_html = "".join(f'<span class="office-badge">{t}</span>' for t in proj["tags"])
            st.markdown(
                f"""
                <div class="office-card" style="padding:0;overflow:hidden;">
                    <div class="office-proj-top">{proj["icon"]} &nbsp;{proj["title"]}</div>
                    <div style="padding:1.2rem 1.35rem;">
                        <p style="color:#475569;font-size:0.94rem;line-height:1.6;">{proj["desc"]}</p>
                        <div style="margin-bottom:1rem;">{tags_html}</div>
                        <a href="{proj["demo"]}" style="color:#1e3a8a;margin-right:1.1rem;font-weight:700;text-decoration:none;">Live Demo</a>
                        <a href="{proj["repo"]}" style="color:#334155;font-weight:700;text-decoration:none;">Repository</a>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_contact():
    st.markdown('<div class="office-section-title">Contact &amp; Inquiry Desk</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1.3], gap="large")

    with left:
        st.markdown(
            """
            <div class="office-directory">
                <h3 style="margin-bottom:1rem;">Direct Contact</h3>
                <p><strong>Email:</strong> vedantmahajan1508@gmail.com</p>
                <p><strong>Phone:</strong> +91 9011985318</p>
                <p><strong>Location:</strong> Pune, India</p>
                <p style="margin-bottom:0;"><strong>LinkedIn:</strong> linkedin.com/in/vedant-mahajan-b18235354</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.form("contact_form", clear_on_submit=True):
            name = st.text_input("Full Name *")
            email = st.text_input("Work / Personal Email *")
            subject = st.text_input("Subject")
            message = st.text_area("Message *", height=120)
            submitted = st.form_submit_button(
                "Submit Inquiry", type="primary", use_container_width=True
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
                            st.success("Inquiry logged and emailed successfully.")
                        else:
                            st.success("Inquiry logged to local inbox.")
                    except Exception as e:
                        st.warning(f"Inquiry saved locally, but email delivery failed: {e}")

    with st.expander("🔒 Admin Inbox — View Logged Submissions"):
        admin_pass = st.text_input("Admin Passcode", type="password", key="admin_pwd")
        expected_pass = st.secrets.get("ADMIN_PASSWORD", "vedant123")
        if admin_pass == expected_pass:
            if os.path.exists(SUBMISSIONS_FILE):
                df = pd.read_csv(SUBMISSIONS_FILE)
                st.dataframe(df, use_container_width=True)
                st.download_button(
                    "Export Submissions CSV",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="contact_submissions.csv",
                    mime="text/csv",
                )
            else:
                st.info("No submissions recorded yet.")
        elif admin_pass:
            st.error("Invalid passcode.")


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

# --- Office Footer ---
st.markdown(
    """
    <div class="office-footer">
        <div><strong>VEDANT MAHAJAN</strong> · Developer &amp; Designer</div>
        <div>&copy; 2026 Vedant Mahajan. All rights reserved.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
