import csv
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Vedant Mahajan - Portfolio",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SUBMISSIONS_FILE = "contact_submissions.csv"
RESUME_PDF_PATH = "resume.pdf"

# --- Custom CSS ---
st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1150px;
        }
        .hero-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 3.5rem 2.5rem;
            border-radius: 18px;
            text-align: center;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 30px rgba(102, 126, 234, 0.25);
        }
        .hero-box h1 {
            color: white !important;
            font-size: 3rem;
            margin-bottom: 0.4rem;
        }
        .hero-subtitle {
            font-size: 1.35rem;
            font-weight: 500;
            opacity: 0.95;
            margin-bottom: 1rem;
        }
        .hero-desc {
            max-width: 720px;
            margin: 0 auto 1.2rem auto;
            font-size: 1.05rem;
            opacity: 0.9;
            line-height: 1.65;
        }
        .section-heading {
            font-size: 2rem;
            font-weight: 700;
            margin: 2.2rem 0 1.2rem 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .info-card {
            background: #ffffff;
            border: 1px solid #eceff4;
            border-radius: 14px;
            padding: 1.5rem;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.05);
            height: 100%;
        }
        .stat-card {
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 10px;
            padding: 1.1rem;
            text-align: center;
        }
        .stat-num {
            font-size: 1.8rem;
            font-weight: 700;
            color: #667eea;
        }
        .stat-lbl {
            color: #555;
            font-size: 0.9rem;
        }
        .exp-card {
            background: #ffffff;
            border-left: 4px solid #667eea;
            border-radius: 10px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.05);
        }
        .exp-date {
            color: #667eea;
            font-weight: 700;
            font-size: 0.9rem;
        }
        .exp-role {
            font-size: 1.25rem;
            font-weight: 700;
            color: #222;
            margin: 0.2rem 0;
        }
        .exp-company {
            color: #666;
            font-weight: 500;
            margin-bottom: 0.6rem;
        }
        .proj-banner {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 2.6rem;
            text-align: center;
            padding: 1.4rem;
            border-radius: 12px 12px 0 0;
        }
        .tag-pill {
            display: inline-block;
            background: #f1f3f8;
            color: #667eea;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin: 0.15rem 0.2rem 0.15rem 0;
        }
        .contact-panel {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 2rem;
            border-radius: 14px;
        }
        .contact-panel h3, .contact-panel h4, .contact-panel p {
            color: white !important;
        }
        .footer-box {
            margin-top: 3rem;
            padding: 1.5rem;
            background: #222;
            color: #eee;
            border-radius: 12px;
            text-align: center;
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
    """Loads resume.pdf if present, otherwise builds a clean text resume fallback."""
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
    """Appends contact form messages to a local CSV file."""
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
    """Sends an email via Gmail SMTP if secrets are configured in .streamlit/secrets.toml."""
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

# --- Top Navigation Bar (Compact Hamburger Popover) ---
nav_options = ["Home", "About", "Skills", "Experience", "Projects", "Contact"]
if "active_section" not in st.session_state:
    st.session_state.active_section = "Home"

# Keep brand title and ☰ button on a single horizontal row even on mobile
st.markdown(
    """
    <style>
        div[data-testid="stHorizontalBlock"]:has(.nav-brand-anchor) {
            flex-wrap: nowrap !important;
            align-items: center !important;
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
    </style>
    """,
    unsafe_allow_html=True,
)

header_left, header_right = st.columns([5, 1])

with header_left:
    st.markdown(
        '<div class="nav-brand-anchor" style="font-size:1.35rem;font-weight:800;'
        'background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);'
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

st.divider()



# --- UI Sections ---
def render_hero():
    st.markdown(
        """
        <div class="hero-box">
            <h1>Vedant Mahajan</h1>
            <div class="hero-subtitle">Developer &amp; Designer</div>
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
                <div style="width:180px;height:180px;border-radius:50%;margin:0 auto;
                            background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
                            display:flex;align-items:center;justify-content:center;
                            color:white;font-size:3rem;font-weight:700;">
                    VM
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right:
        st.write(
            "Hello! I'm Vedant, a passionate developer with over 1 year of experience in creating "
            "digital solutions that make a difference. I enjoy turning complex problems into simple, "
            "beautiful, and intuitive solutions."
        )
        st.write(
            "When I'm not coding, you can find me exploring new technologies, contributing to "
            "open-source projects, or sharing my knowledge through blog posts and mentoring. "
            "I believe in continuous learning and staying up-to-date with the latest industry trends."
        )
        st.write(
            "My goal is to create impactful applications that solve real-world problems while "
            "delivering exceptional user experiences."
        )

        s1, s2, s3 = st.columns(3)
        for col, num, lbl in [
            (s1, "3+", "Projects Completed"),
            (s2, "1+", "Years Experience"),
            (s3, "7+", "Happy Clients"),
        ]:
            with col:
                st.markdown(
                    f'<div class="stat-card"><div class="stat-num">{num}</div>'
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
            st.markdown(f'<div class="info-card"><h4>{category}</h4>', unsafe_allow_html=True)
            for skill_name, pct in items:
                st.markdown(f"**{skill_name}** — {pct}%")
                st.progress(pct / 100.0)
            st.markdown("</div>", unsafe_allow_html=True)


def render_experience():
    st.markdown('<div class="section-heading">Experience</div>', unsafe_allow_html=True)
    for exp in EXPERIENCE_DATA:
        st.markdown(
            f"""
            <div class="exp-card">
                <div class="exp-date">{exp["period"]}</div>
                <div class="exp-role">{exp["role"]}</div>
                <div class="exp-company">{exp["company"]}</div>
                <p style="margin-bottom:0;color:#444;">{exp["summary"]}</p>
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
                <div class="info-card" style="padding:0;overflow:hidden;">
                    <div class="proj-banner">{proj["icon"]}</div>
                    <div style="padding:1.4rem;">
                        <h4>{proj["title"]}</h4>
                        <p style="color:#555;font-size:0.95rem;">{proj["desc"]}</p>
                        <div style="margin-bottom:1rem;">{tags_html}</div>
                        <a href="{proj["demo"]}" style="margin-right:1rem;font-weight:600;">Live Demo</a>
                        <a href="{proj["repo"]}" style="font-weight:600;">GitHub</a>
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
            <div class="contact-panel">
                <h3>Let's Work Together</h3>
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

    # Admin Inbox Viewer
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

# --- Footer ---
st.markdown(
    """
    <div class="footer-box">
        <div style="margin-bottom:0.5rem;">📧 Email &nbsp;|&nbsp; 💼 LinkedIn &nbsp;|&nbsp; 🐙 GitHub &nbsp;|&nbsp; 🐦 Twitter</div>
        <div>&copy; 2025 Vedant Mahajan. All rights reserved.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

