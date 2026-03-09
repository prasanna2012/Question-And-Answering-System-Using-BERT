import streamlit as st

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="🤖",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
body {
    background: linear-gradient(to right, #eef2ff, #fdfbff);
}

h1, h2, h3 {
    color: #4B47E0;
}

.stButton>button {
    background-color: #6C63FF;
    color: white;
    border-radius: 10px;
    height: 45px;
    width: 100%;
    font-size: 16px;
}

.stTextInput>div>div>input,
.stTextArea textarea {
    border-radius: 8px;
    border: 1px solid #ccc;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(to bottom, #6C63FF, #4B47E0);
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- IMPORTS ----------------
from auth import create_user_table, signup, login
from history import create_history_table, save_history, get_history

# ---------------- DATABASE INIT ----------------
create_user_table()
create_history_table()

# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

# ================= LOGIN / SIGNUP PAGE =================
if not st.session_state.logged_in:
    st.markdown("## 🔐 User Authentication")
    st.caption("Secure access to AI-powered document understanding")

    option = st.selectbox("Choose Action", ["Login", "Signup"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if option == "Signup":
        if st.button("Create Account"):
            if signup(username, password):
                st.success("Account created successfully! Please login.")
            else:
                st.error("Username already exists.")

    if option == "Login":
        if st.button("Login"):
            if login(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

# ================= MAIN DASHBOARD =================
else:
    from file_reader import read_txt, read_pdf, read_docx
    from qa_model import get_answer

    # -------- SIDEBAR --------
    st.sidebar.title("🤖 Dashboard")
    st.sidebar.write(f"👤 User: **{st.session_state.username}**")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # -------- PROFESSIONAL DASHBOARD LAYOUT --------
    st.markdown("## 🤖 AI Document Assistant")
    st.caption("Powered by BERT | Secure Login | Smart Document Understanding")

    uploaded_file = st.file_uploader(
        "Upload Document (PDF / TXT / DOCX)",
        type=["pdf", "txt", "docx"]
    )

    context = ""

    if uploaded_file:
        if uploaded_file.type == "text/plain":
            context = read_txt(uploaded_file)
        elif uploaded_file.type == "application/pdf":
            context = read_pdf(uploaded_file)
        elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            context = read_docx(uploaded_file)

    context = st.text_area("📄 Document Content", value=context, height=260)

    col1, col2 = st.columns(2)

    # -------- DOCUMENT EXPLANATION --------
    with col1:
        st.subheader("📄 Document Explanation")
        if st.button("Explain Full Document"):
            if context:
                answer, score = get_answer(
                    "Explain this document in simple terms",
                    context
                )
                st.write(answer)
                # PROFESSIONAL CONFIDENCE DISPLAY
                st.metric("Confidence Score", f"{score*100:.2f}%")
            else:
                st.warning("Please upload or paste document content.")

    # -------- QUESTION ANSWERING --------
    with col2:
        st.subheader("❓ Ask a Question")
        question = st.text_input("Enter your question")

        if st.button("Get Answer"):
            if question and context:
                answer, score = get_answer(question, context)
                save_history(st.session_state.username, question, answer)

                st.write(answer)
                # PROFESSIONAL CONFIDENCE DISPLAY
                st.metric("Confidence Score", f"{score*100:.2f}%")
            else:
                st.warning("Provide document and question.")

    # -------- HISTORY --------
    st.subheader("🕘 Question History")
    history = get_history(st.session_state.username)

    if history:
        for q, a in history:
            st.markdown(f"**Q:** {q}")
            st.markdown(f"**A:** {a}")
            st.markdown("---")
    else:
        st.info("No questions asked yet.")
