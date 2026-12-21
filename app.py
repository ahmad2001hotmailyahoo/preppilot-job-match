import streamlit as st
from pypdf import PdfReader

import db
from ai_analysis import PROVIDERS, analyse

st.set_page_config(page_title="PrepPilot", page_icon="🧭", layout="wide")
db.init()
st.session_state.setdefault("chat_id", None)  # None means a new chat

# Streamlit has only a left sidebar, so CSS pins this container to the right
st.markdown("""
<style>
@media (min-width: 900px) {
  .st-key-history {
    position: fixed; top: 0; right: 0; bottom: 0; width: 17rem !important;
    padding: 4rem 1rem 1rem; overflow-y: auto; flex-wrap: nowrap;
    background: rgba(128, 128, 128, 0.1); z-index: 1000;
  }
  [data-testid="stMainBlockContainer"],
  [data-testid="stBottomBlockContainer"] { padding-right: 19rem; }
}
</style>
""", unsafe_allow_html=True)


def apply_theme():
    dark = st.session_state.dark
    colors = {
        "theme.base": "dark" if dark else "light",
        "theme.backgroundColor": "#0E1117" if dark else "#FFFFFF",
        "theme.secondaryBackgroundColor": "#262730" if dark else "#F0F2F6",
        "theme.textColor": "#FAFAFA" if dark else "#111111",
    }
    for name, value in colors.items():
        st._config.set_option(name, value)


def open_chat(chat_id):
    st.session_state.chat_id = chat_id


def show_skills(label, skills, color):
    st.write(f"**{label}**")
    if skills:
        with st.container(horizontal=True):
            for skill in skills:
                st.badge(skill, color=color)
    else:
        st.caption("None found")


def show_exchange(job, reply):
    with st.chat_message("user"):
        st.text(job)
    with st.chat_message("assistant"):
        st.caption(reply["provider"])
        show_skills("You have", reply["matched"], "green")
        show_skills("To work on", reply["missing"], "orange")
        st.write(reply["advice"])


# Left sidebar: settings and CV
with st.sidebar:
    st.title("PrepPilot")
    st.session_state.setdefault("dark", st.get_option("theme.base") == "dark")
    st.toggle("Dark mode", key="dark")
    provider = st.selectbox("AI provider", list(PROVIDERS))

    # keeps the typed CV when you switch to PDF and back
    st.session_state.cv = st.session_state.get("cv", "")
    source = st.radio("How will you add your CV?",
                      ["Upload PDF", "Type or paste"], horizontal=True)
    cv = ""
    if source == "Type or paste":
        cv = st.text_area("Your CV", height=200, key="cv",
                          placeholder="Type or paste your CV here")
    else:
        pdf = st.file_uploader("Your CV (PDF)", type="pdf")
        if pdf:
            pages = PdfReader(pdf).pages
            cv = "\n".join(page.extract_text() or "" for page in pages)
            if cv.strip():
                st.caption(f"Using {pdf.name}")
            else:
                st.warning("No text found. This PDF may be a scanned image.")

# Apply a theme change, then rerun so the browser receives the new colours.
# This comes after the sidebar so your CV and provider choices are kept.
if st.session_state.dark != (st.get_option("theme.base") == "dark"):
    apply_theme()
    st.rerun()

# Right panel: new chat and history
with st.container(key="history"):
    st.button("New chat", type="primary", on_click=open_chat, args=(None,),
              width="stretch")
    st.subheader("Your chats")
    for chat_id, title in db.list_chats():
        st.button(title, key=f"chat-{chat_id}", on_click=open_chat,
                  args=(chat_id,), width="stretch",
                  disabled=chat_id == st.session_state.chat_id)

# Middle: the chat
messages = db.get_messages(st.session_state.chat_id)

if not messages:
    st.header("How well do you fit the job?")
    st.write("Add your CV in the sidebar, then paste a job description below.")

for job, reply in messages:
    show_exchange(job, reply)

job = st.chat_input("Paste a job description")

if job:
    if not cv.strip():
        st.warning("Add your CV in the sidebar, then send the job again.")
        st.code(job, language=None)
    else:
        try:
            with st.spinner("Analysing..."):
                result = analyse(cv, job, provider)
        except Exception as e:
            st.error(f"{provider} failed: {e}")
            st.code(job, language=None)
        else:
            if st.session_state.chat_id is None:
                title = job.strip().splitlines()[0][:40]
                st.session_state.chat_id = db.create_chat(title)
            reply = {"provider": provider, **result.model_dump()}
            db.add_message(st.session_state.chat_id, job, reply)
            st.rerun()