"""
Cold Email Replier — Streamlit + CrewAI
Generate cold outreach emails and AI-powered replies automatically.
"""

import os
from datetime import datetime

import streamlit as st

from agents.email_crew import ColdEmailCrew
from utils.email_utils import parse_email, send_email_smtp

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Cold Email Replier",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
_DEFAULTS = {
    "openai_api_key": "",
    "llm_model": "gpt-4o-mini",
    "your_company": "",
    "your_name": "",
    "your_role": "",
    "your_product": "",
    "your_value_prop": "",
    "your_email": "",
    "target_company": "",
    "target_contact": "",
    "target_industry": "",
    "target_notes": "",
    "target_email": "",
    "email_goal": "Schedule a 15-minute intro call",
    "smtp_host": "smtp.gmail.com",
    "smtp_port": 587,
    "smtp_user": "",
    "smtp_password": "",
    "email_history": [],
    "last_generated": "",
    "last_subject": "",
}

for key, default in _DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default


def apply_api_key() -> bool:
    """Push sidebar API key into the environment for CrewAI / LangChain."""
    key = st.session_state.openai_api_key.strip()
    if key:
        os.environ["OPENAI_API_KEY"] = key
        return True
    os.environ.pop("OPENAI_API_KEY", None)
    return False


def build_crew_inputs(**extra) -> dict:
    base = {
        "your_company": st.session_state.your_company,
        "your_name": st.session_state.your_name,
        "your_role": st.session_state.your_role,
        "your_product": st.session_state.your_product,
        "your_value_prop": st.session_state.your_value_prop,
        "target_company": st.session_state.target_company,
        "target_contact": st.session_state.target_contact,
        "target_industry": st.session_state.target_industry,
        "target_notes": st.session_state.target_notes,
        "email_goal": st.session_state.email_goal,
    }
    base.update(extra)
    return base


def save_to_history(email_type: str, subject: str, body: str) -> None:
    st.session_state.email_history.insert(
        0,
        {
            "type": email_type,
            "subject": subject,
            "body": body,
            "target": st.session_state.target_company,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        },
    )


# ---------------------------------------------------------------------------
# Sidebar — API keys & company config
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Configuration")

    # --- API Key (real-time) ---
    st.subheader("🔑 API Keys")
    st.session_state.openai_api_key = st.text_input(
        "OpenAI API Key",
        value=st.session_state.openai_api_key,
        type="password",
        placeholder="sk-...",
        help="Paste your OpenAI key here. Applied immediately when you generate.",
    )
    api_ready = apply_api_key()
    if api_ready:
        st.success("API key active", icon="✅")
    else:
        st.warning("Add your OpenAI API key to enable generation.", icon="⚠️")

    st.session_state.llm_model = st.selectbox(
        "LLM Model",
        ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
        index=["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"].index(
            st.session_state.llm_model
        )
        if st.session_state.llm_model
        in ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]
        else 0,
    )

    st.divider()

    # --- Your company ---
    st.subheader("🏢 Your Company")
    st.session_state.your_company = st.text_input(
        "Company Name", value=st.session_state.your_company
    )
    st.session_state.your_name = st.text_input(
        "Your Name", value=st.session_state.your_name
    )
    st.session_state.your_role = st.text_input(
        "Your Role", value=st.session_state.your_role, placeholder="e.g. Founder, SDR"
    )
    st.session_state.your_email = st.text_input(
        "Your Email", value=st.session_state.your_email
    )
    st.session_state.your_product = st.text_area(
        "Product / Service",
        value=st.session_state.your_product,
        height=80,
        placeholder="What do you sell or offer?",
    )
    st.session_state.your_value_prop = st.text_area(
        "Value Proposition",
        value=st.session_state.your_value_prop,
        height=80,
        placeholder="What problem do you solve? Key differentiator?",
    )

    st.divider()

    # --- Target company ---
    st.subheader("🎯 Target Company")
    st.session_state.target_company = st.text_input(
        "Company Name", value=st.session_state.target_company, key="tgt_co"
    )
    st.session_state.target_contact = st.text_input(
        "Contact Name", value=st.session_state.target_contact, placeholder="Jane Doe"
    )
    st.session_state.target_email = st.text_input(
        "Contact Email", value=st.session_state.target_email
    )
    st.session_state.target_industry = st.text_input(
        "Industry", value=st.session_state.target_industry, placeholder="SaaS, FinTech..."
    )
    st.session_state.target_notes = st.text_area(
        "Research Notes",
        value=st.session_state.target_notes,
        height=80,
        placeholder="Recent news, pain points, mutual connections...",
    )
    st.session_state.email_goal = st.text_input(
        "Email Goal / CTA",
        value=st.session_state.email_goal,
    )

    st.divider()

    # --- SMTP (optional auto-send) ---
    with st.expander("📤 SMTP Auto-Send (optional)"):
        st.caption("Configure to send emails directly from the app.")
        st.session_state.smtp_host = st.text_input(
            "SMTP Host", value=st.session_state.smtp_host
        )
        st.session_state.smtp_port = st.number_input(
            "SMTP Port", value=st.session_state.smtp_port, min_value=1, max_value=65535
        )
        st.session_state.smtp_user = st.text_input(
            "SMTP Username", value=st.session_state.smtp_user
        )
        st.session_state.smtp_password = st.text_input(
            "SMTP Password / App Password",
            value=st.session_state.smtp_password,
            type="password",
        )


# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------
st.title("📧 Cold Email Replier")
st.caption(
    "AI-powered cold outreach & reply agent powered by **CrewAI**. "
    "Configure your company and target in the sidebar, then generate or reply."
)

if not st.session_state.target_company:
    st.info("👈 Set a **Target Company** in the sidebar to get started.")

tab_generate, tab_reply, tab_history = st.tabs(
    ["✉️ Generate Cold Email", "💬 Reply to Email", "📋 History"]
)

# ---------------------------------------------------------------------------
# Tab 1 — Generate cold email
# ---------------------------------------------------------------------------
with tab_generate:
    st.subheader("Generate Initial Cold Email")
    st.write(
        f"Targeting **{st.session_state.target_company or '—'}** "
        f"({st.session_state.target_contact or 'contact TBD'})"
    )

    generate_btn = st.button(
        "🚀 Generate Cold Email",
        type="primary",
        disabled=not api_ready,
        use_container_width=True,
    )

    if generate_btn:
        if not st.session_state.your_company or not st.session_state.target_company:
            st.error("Fill in **Your Company** and **Target Company** in the sidebar.")
        else:
            with st.status("CrewAI agents working...", expanded=True) as status:
                st.write("📊 Strategy Analyst — analyzing target & crafting angle...")
                try:
                    crew = ColdEmailCrew(model=st.session_state.llm_model)
                    result = crew.generate_cold_email(build_crew_inputs())
                    subject, body = parse_email(result)
                    st.session_state.last_generated = body
                    st.session_state.last_subject = subject
                    save_to_history("Cold Email", subject, body)
                    status.update(label="Email generated!", state="complete")
                except Exception as exc:
                    status.update(label="Generation failed", state="error")
                    st.error(f"Error: {exc}")

    if st.session_state.last_generated:
        st.divider()
        st.text_input("Subject", value=st.session_state.last_subject, key="cold_subj")
        edited_body = st.text_area(
            "Email Body",
            value=st.session_state.last_generated,
            height=280,
            key="cold_body",
        )

        send_col, copy_col = st.columns(2)
        with send_col:
            if st.button("📤 Send Email", use_container_width=True):
                if not st.session_state.smtp_user or not st.session_state.target_email:
                    st.error("Configure SMTP and Target Contact Email in the sidebar.")
                else:
                    try:
                        send_email_smtp(
                            smtp_host=st.session_state.smtp_host,
                            smtp_port=int(st.session_state.smtp_port),
                            smtp_user=st.session_state.smtp_user,
                            smtp_password=st.session_state.smtp_password,
                            from_email=st.session_state.your_email or st.session_state.smtp_user,
                            to_email=st.session_state.target_email,
                            subject=st.session_state.last_subject,
                            body=edited_body,
                        )
                        st.success(f"Sent to {st.session_state.target_email}!")
                    except Exception as exc:
                        st.error(f"Send failed: {exc}")
        with copy_col:
            st.code(
                f"Subject: {st.session_state.last_subject}\n\n{edited_body}",
                language=None,
            )

# ---------------------------------------------------------------------------
# Tab 2 — Reply to incoming email
# ---------------------------------------------------------------------------
with tab_reply:
    st.subheader("Reply to Incoming Email")
    st.caption(
        "Paste the email you received. The AI crew will analyze it and draft a reply "
        f"on behalf of {st.session_state.your_company or 'your company'}."
    )

    incoming = st.text_area(
        "Incoming Email",
        height=200,
        placeholder=(
            "Paste the full email you received here...\n\n"
            "From: prospect@company.com\n"
            "Subject: Re: Quick question about...\n\n"
            "Hi, thanks for reaching out..."
        ),
        key="incoming_email",
    )

    auto_send = st.checkbox(
        "Auto-send reply after generation (requires SMTP)",
        value=False,
    )

    if st.button(
        "🤖 Generate & Reply",
        type="primary",
        disabled=not api_ready or not incoming.strip(),
        use_container_width=True,
    ):
        if not st.session_state.your_company:
            st.error("Fill in **Your Company** details in the sidebar.")
        else:
            with st.status("CrewAI agents drafting reply...", expanded=True) as status:
                st.write("📊 Strategy Analyst — analyzing incoming message...")
                st.write("✍️ Email Writer — crafting reply...")
                try:
                    crew = ColdEmailCrew(model=st.session_state.llm_model)
                    result = crew.generate_reply(
                        build_crew_inputs(incoming_email=incoming)
                    )
                    subject, body = parse_email(result)
                    st.session_state.last_generated = body
                    st.session_state.last_subject = subject
                    st.session_state.last_reply_body = body
                    save_to_history("Reply", subject, body)
                    status.update(label="Reply generated!", state="complete")

                    if auto_send and st.session_state.smtp_user and st.session_state.target_email:
                        send_email_smtp(
                            smtp_host=st.session_state.smtp_host,
                            smtp_port=int(st.session_state.smtp_port),
                            smtp_user=st.session_state.smtp_user,
                            smtp_password=st.session_state.smtp_password,
                            from_email=st.session_state.your_email or st.session_state.smtp_user,
                            to_email=st.session_state.target_email,
                            subject=subject,
                            body=body,
                        )
                        st.success(f"Reply auto-sent to {st.session_state.target_email}!")
                except Exception as exc:
                    status.update(label="Reply failed", state="error")
                    st.error(f"Error: {exc}")

    if st.session_state.get("last_reply_body") or (
        st.session_state.last_generated and st.session_state.email_history
        and st.session_state.email_history[0]["type"] == "Reply"
    ):
        st.divider()
        st.markdown("**Generated Reply**")
        st.text_input(
            "Reply Subject",
            value=st.session_state.last_subject,
            key="reply_subj",
        )
        reply_body = st.text_area(
            "Reply Body",
            value=st.session_state.get("last_reply_body", st.session_state.last_generated),
            height=280,
            key="reply_body",
        )

        if st.button("📤 Send This Reply", key="send_reply_btn"):
            if not st.session_state.smtp_user or not st.session_state.target_email:
                st.error("Configure SMTP and Target Contact Email in the sidebar.")
            else:
                try:
                    send_email_smtp(
                        smtp_host=st.session_state.smtp_host,
                        smtp_port=int(st.session_state.smtp_port),
                        smtp_user=st.session_state.smtp_user,
                        smtp_password=st.session_state.smtp_password,
                        from_email=st.session_state.your_email or st.session_state.smtp_user,
                        to_email=st.session_state.target_email,
                        subject=st.session_state.last_subject,
                        body=reply_body,
                    )
                    st.success(f"Reply sent to {st.session_state.target_email}!")
                except Exception as exc:
                    st.error(f"Send failed: {exc}")

# ---------------------------------------------------------------------------
# Tab 3 — History
# ---------------------------------------------------------------------------
with tab_history:
    st.subheader("Email History")
    if not st.session_state.email_history:
        st.info("No emails generated yet.")
    else:
        if st.button("Clear History"):
            st.session_state.email_history = []
            st.rerun()

        for i, entry in enumerate(st.session_state.email_history):
            with st.expander(
                f"[{entry['type']}] {entry['subject']} → {entry['target']} "
                f"({entry['timestamp']})"
            ):
                st.markdown(f"**Subject:** {entry['subject']}")
                st.text(entry["body"])
                if st.button("Reuse", key=f"reuse_{i}"):
                    st.session_state.last_generated = entry["body"]
                    st.session_state.last_subject = entry["subject"]
                    st.success("Loaded into editor. Switch to the Generate or Reply tab.")
