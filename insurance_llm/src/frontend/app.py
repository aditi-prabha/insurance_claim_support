import json
from pathlib import Path

# import bcrypt
import streamlit as st
from src.frontend.api_client import (
    chat,
    assess_claim,
    review_claim,
    get_pending_reviews,
    get_assessment,
    get_review_history,
    get_claims,
    get_chat_history
)



st.set_page_config(
    page_title="KnowledgeHub Insurance",
    layout="wide"
)


# ==================================================
# STYLING
# ===# ==================================================
# MODERN KNOWLEDGEHUB UI THEME
# ==================================================

st.markdown("""
<style>

/* ===== GLOBAL APP ===== */

.stApp {
    background: linear-gradient(
        135deg,
        #F7F7F0 0%,
        #EDF1E5 55%,
        #E5EBD9 100%
    );
    color: #30382B;
}

/* ===== FULL WIDTH CONTENT ===== */

.block-container {
    max-width: 96% !important;
    width: 96% !important;
    padding: 2rem 2.5rem 4rem !important;
}

/* ===== HEADER ===== */

h1 {
    color: #34452B !important;
    font-size: 3rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2 {
    color: #556B2F !important;
    font-size: 2rem !important;
    font-weight: 750 !important;
}

h3 {
    color: #667C45 !important;
    font-size: 1.45rem !important;
    font-weight: 700 !important;
}

p, label {
    color: #30382B !important;
    font-size: 1rem !important;
}

/* ===== TABS ===== */

.stTabs [data-baseweb="tab-list"] {
    gap: 16px;
    background: #FFFFFA;
    padding: 14px;
    border-radius: 18px;
    box-shadow: 0 6px 24px rgba(52,69,43,0.08);
}

.stTabs [data-baseweb="tab"] {
    background: #EDF1E5;
    border-radius: 12px;
    padding: 14px 28px;
    color: #556B2F;
    font-size: 1.05rem;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    background: #DCE6CC !important;
    color: #34452B !important;
    border-bottom: 3px solid #556B2F;
}

/* ===== BUTTONS ===== */

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(
        120deg,
        #556B2F,
        #728B4B
    ) !important;
    color: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 12px 28px !important;
    font-weight: 650 !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(85,107,47,0.2);
    transition: all 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #34452B !important;
    color: #FFFFFF !important;
    transform: translateY(-2px);
}

/* ===== INPUTS ===== */

.stTextInput input,
.stTextArea textarea {
    background: #FFFFFA !important;
    color: #30382B !important;
    border: 1px solid #C8D4B8 !important;
    border-radius: 12px !important;
    font-size: 1rem !important;
    padding: 12px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #556B2F !important;
    box-shadow: 0 0 0 3px rgba(85,107,47,0.12) !important;
}

/* ===== CHAT INPUT ===== */

[data-testid="stChatInput"] {
    background: #FFFFFA !important;
    border: 1px solid #C8D4B8 !important;
    border-radius: 14px !important;
}

/* ===== CHAT MESSAGES ===== */

[data-testid="stChatMessage"] {
    background: #FFFFFA;
    border: 1px solid #DCE4D1;
    border-left: 5px solid #728B4B;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 14px;
    box-shadow: 0 5px 18px rgba(52,69,43,0.05);
}

/* ===== FORMS ===== */

[data-testid="stForm"] {
    background: #FFFFFA;
    border: 1px solid #DCE4D1;
    border-radius: 18px;
    padding: 26px;
    box-shadow: 0 8px 28px rgba(52,69,43,0.06);
}

/* ===== METRICS ===== */

[data-testid="stMetric"] {
    background: #FFFFFA;
    border-left: 5px solid #556B2F;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(52,69,43,0.06);
}

/* ===== EXPANDERS ===== */

[data-testid="stExpander"] {
    background: #FFFFFA;
    border: 1px solid #DCE4D1;
    border-radius: 14px;
}

/* ===== DATAFRAMES ===== */

[data-testid="stDataFrame"] {
    border: 1px solid #DCE4D1;
    border-radius: 14px;
    overflow: hidden;
}

/* ===== DIVIDERS ===== */

hr {
    border-color: #C8D4B8;
    margin: 28px 0;
}

/* ===== ALERTS ===== */

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* ===== CAPTIONS ===== */

.stCaption,
[data-testid="stCaptionContainer"] {
    color: #6B765E !important;
}

/* ===== MOBILE RESPONSIVE ===== */

@media (max-width: 768px) {
    .block-container {
        width: 100% !important;
        max-width: 100% !important;
        padding: 1rem !important;
    }

    h1 {
        font-size: 2rem !important;
    }

    h2 {
        font-size: 1.5rem !important;
    }
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR: CONNECTION & WORKSPACE
# ==========================================

import requests

with st.sidebar:

    st.header("🌿 Workspace")

    st.divider()

    session_id = st.text_input(
        "Session ID",
        value="user01",
        key="workspace_session_id"
    )

    user_role = st.selectbox(
        "Working As",
        [
            "Claim Officer",
            "Claim Reviewer"
        ]
    )

    st.divider()

    st.subheader("🔌 API Connection")

    if st.button("Check API", use_container_width=True):

        try:
            response = requests.get(
                "http://127.0.0.1:8000/openapi.json",
                timeout=5
            )

            if response.status_code == 200:
                st.success("✅ Backend Connected")

            else:
                st.error("❌ Backend Unavailable")

        except requests.RequestException:
            st.error("❌ Cannot connect to FastAPI")

    st.divider()

    st.caption("KnowledgeHub Insurance Assistant")

st.title("🚗 KnowledgeHub | Smart Insurance")
st.caption(
    "AI-Powered Claims Management • Policy Intelligence • Human Review"
)


# ==================================================
# DOCUMENT NAMES
# ==================================================

@st.cache_data
def load_document_names():

    path = Path("data/metadata/document_metadata.json")

    if not path.exists():
        return {}

    with open(path, encoding="utf-8") as file:
        documents = json.load(file)

    return {
        item["document_id"]: item.get("title", item["document_id"])
        for item in documents
    }


DOCUMENT_NAMES = load_document_names()


def show_sources(sources):

    seen = set()

    for source in sources:

        doc_id = source.get("document_id")
        page = source.get("page")

        key = (doc_id, page)

        if key not in seen:

            title = DOCUMENT_NAMES.get(doc_id, doc_id)

            st.caption(
                f"{title} ({doc_id}), Page {page}"
            )

            seen.add(key)


# ==================================================
# REVIEW STATUS DISPLAY
# ==================================================

def show_review_status(status):

    if status == "pending":
        st.info("⏳ Awaiting Human Review")

    elif status == "approved":
        st.success("✅ Preliminary Assessment Approved")

    elif status == "rejected":
        st.error("❌ Preliminary Assessment Rejected")

    elif status == "amended":
        st.warning("✏️ Preliminary Assessment Amended")


# # ==================================================
# # REVIEWER LOGIN
# # ==================================================

# def verify_reviewer(reviewer_id, password):

#     with open(
#         "data/reviewer_users.json",
#         encoding="utf-8"
#     ) as file:

#         data = json.load(file)

#     for reviewer in data["reviewers"]:

#         if reviewer["reviewer_id"] == reviewer_id:

#             return bcrypt.checkpw(
#                 password.encode(),
#                 reviewer["password_hash"].encode()
#             )

#     return False


# if "reviewer_logged_in" not in st.session_state:
#     st.session_state.reviewer_logged_in = False

# if "reviewer_id" not in st.session_state:
#     st.session_state.reviewer_id = None


# ==================================================
# TABS
# ==================================================

# ==================================================
# THREE ROLE-BASED TABS
# ==================================================

tab1, tab2 = st.tabs([
    "👤 Customer Portal",
    "📊 Workspace"
])

# ==================================================
# TAB 1: CUSTOMER PORTAL
# ==================================================

with tab1:
    st.header("👤 Customer Portal")

    st.subheader("🤖 Ask KnowledgeHub AI")


    if "loaded_chat_session" not in st.session_state:
        st.session_state.loaded_chat_session = None

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Load history when session changes
    if st.session_state.loaded_chat_session != session_id:

        st.session_state.chat_history = []

        if session_id:
            response = get_chat_history(session_id)

            if "error" in response:
                st.error(response["error"])
            else:
                for turn in response.get("history", []):
                    st.session_state.chat_history.append({
                        "role": "user",
                        "content": turn["question"]
                    })

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": turn["answer"]
                    })

                st.session_state.loaded_chat_session = session_id

    # Input appears above conversation history
    question = st.chat_input(
        "Ask about insurance policies or claims"
    )

    if question and session_id:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.spinner("Getting answer..."):
            result = chat(question, session_id)

        if "error" in result:
            st.error(result["error"])

        else:
            answer = result.get("answer", "")
            sources = result.get("sources", [])

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

    elif question:
        st.warning("Please enter a Session ID.")

    # Conversation appears below input
    # Display newest conversation first
    history = st.session_state.chat_history

    for i in range(len(history) - 2, -1, -2):

        # User question
        user_message = history[i]

        with st.chat_message("user"):
            st.markdown(user_message["content"])

        # Assistant answer
        if i + 1 < len(history):

            assistant_message = history[i + 1]

            with st.chat_message("assistant"):
                st.markdown(assistant_message["content"])

                if assistant_message.get("sources"):
                    show_sources(assistant_message["sources"])
    st.divider()

    st.subheader("🔍 Track Claim Status")

    customer_claim_id = st.text_input(
        "Enter your Claim ID",
        help="Your Claim ID is provided when the claims officer registers your claim."
    )

    if st.button("Check Claim Status"):
        if not customer_claim_id.strip():
            st.warning("Please enter a Claim ID.")
        else:
            response = get_claims(search=customer_claim_id.strip())

            if "error" in response:
                st.error(response["error"])
            else:
                claims = response.get("claims", [])

                claim = next(
                    (
                        item for item in claims
                        if item["claim_id"].upper()
                        == customer_claim_id.strip().upper()
                    ),
                    None
                )

                if claim:
                    st.success("Claim found")
                    st.write("Claim ID:", claim["claim_id"])
                    st.write(
                        "Claim Status:",
                        claim.get("claim_status", "Unknown")
                    )
                else:
                    st.warning("Claim not found.")

# ==================================================
# TAB 2: CLAIMS OFFICER DASHBOARD
# ==================================================

with tab2:
    if user_role == "Claim Officer":

        st.header("📊 Claims Officer Dashboard")

        st.caption(
            "Select an existing claim, run an AI assessment, "
            "and track its review status."
        )

        # ==========================================
        # 1. AI CLAIM ASSESSMENT
        # ==========================================

        st.subheader("🧠 AI-Powered Claim Assessment")

        st.info(
            "Enter an existing Claim ID from the claims dataset "
            "to generate a preliminary assessment."
        )

        claim_id = st.text_input(
            "Enter Claim ID for Assessment",
            placeholder="Example: CLM-1004"
        )

        if st.button("Start Assessment"):

            if not claim_id.strip():

                st.warning("Please enter a Claim ID.")

            else:

                with st.spinner("Running AI assessment..."):

                    result = assess_claim(claim_id.strip())

                if "error" in result:

                    st.error(result["error"])

                else:

                    st.session_state.assessment = result

        # ==========================================
        # 2. ASSESSMENT RESULT
        # ==========================================

        if "assessment" in st.session_state:

            result = st.session_state.assessment

            report = result.get("report") or {}

            policy = report.get("policy_result") or {}

            estimate = report.get("estimate") or {}

            st.divider()

            st.subheader("📋 Assessment Result")

            st.write("**Claim ID:**", result.get("claim_id"))

            st.write("**Workflow Status:**", result.get("status"))

            st.write("**Coverage Decision:**", policy.get("coverage_result"))

            st.write("**Policy Explanation:**")
            st.info(policy.get("explanation", "Not available"))

            st.metric(
                "Indicative Repair Estimate",
                f"₹{estimate.get('total', 0):,.2f}"
            )
            # st.write(
            #     "Claim ID:",
            #     result.get("claim_id")
            # )

            # st.write(
            #     "Workflow Status:",
            #     result.get("status")
            # )

            # st.write(
            #     "Coverage:",
            #     policy.get("coverage_result")
            # )

            # st.write(
            #     "Policy Explanation:",
            #     policy.get("explanation")
            # )

            # st.metric(
            #     "Indicative Repair Estimate",
            #     f"₹{estimate.get('total', 0):,.2f}"
            # )

            missing = report.get(
                "missing_information", []
            )

            if missing:
                st.warning("📄 Missing / Required Documents")

                for item in missing:
                    st.write("•", item.replace("_", " ").title())

            latest = get_assessment(result["claim_id"])

            if "error" not in latest:

                show_review_status(
                    latest.get(
                        "review_status",
                        "pending"
                    )
                )

            elif result.get("awaiting_review"):

                st.info("Awaiting Human Review")

            with st.expander("📚 Policy References"):

                show_sources(
                    result.get("citations", [])
                )

        st.divider()

        # ==========================================
        # 3. TRACK ASSESSMENT
        # ==========================================

        st.subheader("📊 Track Assessment")

        track_id = st.text_input(
            "Claim ID to Track",
            placeholder="Example: CLM-1004"
        )

        if st.button("Check Assessment Status"):

            if not track_id.strip():

                st.warning("Enter a Claim ID.")

            else:

                st.session_state.tracked_assessment = (
                    get_assessment(track_id.strip())
                )

        if "tracked_assessment" in st.session_state:

            tracked = st.session_state.tracked_assessment

            if "error" in tracked:

                st.error(tracked["error"])

            else:

                st.write(
                    "Claim ID:",
                    tracked.get("claim_id")
                )

                st.write(
                    "Workflow Status:",
                    tracked.get("status")
                )

                show_review_status(
                    tracked.get(
                        "review_status",
                        "pending"
                    )
                )

        st.divider()

        # ==========================================
        # 4. ALL CLAIMS
        # ==========================================

        st.subheader("📂 Available Claims")

        st.caption(
            "Browse existing claims and copy a Claim ID "
            "to run an assessment."
        )

        col1, col2 = st.columns(2)

        with col1:

            search = st.text_input(
                "Search Claim ID or Policy Number"
            )

        with col2:

            status = st.selectbox(
                "Filter by Claim Status",
                [
                    "All",
                    "registered",
                    "under_review",
                    "pending_documents",
                    "pending_review",
                    "escalated",
                    "closed"
                ]
            )

        response = get_claims(
            search=search,
            status="" if status == "All" else status
        )

        if "error" in response:

            st.error(response["error"])

        else:

            claims = response.get("claims", [])

            st.metric(
                "Matching Claims",
                len(claims)
            )

            if claims:

                import pandas as pd

                df = pd.DataFrame(claims)

                columns = [
                    "claim_id",
                    "policy_number",
                    "claim_status",
                    "damage_type",
                    "incident_date"
                ]

                df = df[
                    [
                        column
                        for column in columns
                        if column in df.columns
                    ]
                ]

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No matching claims.")
# ==================================================
# TAB 3: HUMAN REVIEW
# ==================================================

with tab2:
    if user_role == "Claim Reviewer":

    # ==========================================
    # REVIEWER LOGIN DISABLED
    # ==========================================

    # if not st.session_state.reviewer_logged_in:
    #     st.header("🔐 Reviewer Login")
    #
    #     reviewer_id = st.text_input(
    #         "Reviewer ID",
    #         key="login_reviewer_id"
    #     )
    #
    #     password = st.text_input(
    #         "Password",
    #         type="password",
    #         key="login_password"
    #     )
    #
    #     if st.button("Login"):
    #         if verify_reviewer(reviewer_id, password):
    #             st.session_state.reviewer_logged_in = True
    #             st.session_state.reviewer_id = reviewer_id
    #             st.rerun()
    #         else:
    #             st.error("Invalid reviewer ID or password")

    # ==========================================
    # DIRECT ACCESS TO HUMAN REVIEW
    # ==========================================

        st.header("✅ Human Review Dashboard")

        # Fixed reviewer for local testing
        reviewer_id = "aditi_reviewer"

        st.write("Reviewer:", reviewer_id)

        # Logout disabled
        # if st.button("Logout"):
        #     st.session_state.reviewer_logged_in = False
        #     st.session_state.reviewer_id = None
        #     st.rerun()

        # ==========================================
        # PENDING ASSESSMENTS
        # ==========================================

        pending = get_pending_reviews()

        if isinstance(pending, dict) and "error" in pending:
            st.error(pending["error"])

        elif not pending:
            st.info("No pending assessments.")

        else:
            st.subheader("Pending Assessments")

            selected = st.selectbox(
                "Select Assessment",
                pending,
                format_func=lambda item: (
                    f"{item['claim_id']} | "
                    f"{item['status']} | "
                    f"{item['thread_id'][:8]}"
                )
            )

            review_claim_id = selected["claim_id"]
            thread_id = selected["thread_id"]

            st.write("Claim ID:", review_claim_id)
            st.write("Assessment Status:", selected["status"])

            details = get_assessment(review_claim_id)

            if "error" in details:
                st.error(details["error"])

            else:
                report = details.get("report") or {}
                policy = report.get("policy_result") or {}
                estimate = report.get("estimate") or {}

                st.subheader("Preliminary Assessment")

                st.write("Summary:", report.get("summary"))
                st.write(
                    "Coverage:",
                    policy.get("coverage_result")
                )
                st.write(
                    "Explanation:",
                    policy.get("explanation")
                )

                st.metric(
                    "Indicative Repair Estimate",
                    f"₹{estimate.get('total', 0):,.2f}"
                )

                missing = report.get(
                    "missing_information", []
                )

                if missing:
                    st.warning(
                        "Missing/conditional evidence: "
                        + ", ".join(missing)
                    )

                with st.expander("Policy References"):
                    show_sources(
                        report.get("citations", [])
                    )

                st.divider()

                # ==========================================
                # SUBMIT HUMAN REVIEW
                # ==========================================

                st.subheader("Submit Review")

                st.write("Reviewer:", reviewer_id)

                decision = st.selectbox(
                    "Review Decision",
                    ["approved", "rejected", "amended"]
                )

                comments = st.text_area(
                    "Reviewer Comments"
                )

                if st.button("Submit Review"):

                    result = review_claim(
                        review_claim_id,
                        {
                            "thread_id": thread_id,
                            "reviewer_id": reviewer_id,
                            "decision": decision,
                            "comments": comments
                        }
                    )

                    if "error" in result:
                        st.error(result["error"])

                    else:
                        st.success(
                            "Review completed successfully!"
                        )

                        st.session_state.pop(
                            "assessment", None
                        )

                        st.rerun()

        # ==========================================
        # REVIEW HISTORY
        # ==========================================

        st.divider()

        st.subheader("📜 Review History")

        history = get_review_history()

        if isinstance(history, list) and history:

            import pandas as pd

            df = pd.DataFrame(history)

            df["reviewed_at"] = pd.to_datetime(
                df["reviewed_at"],
                utc=True
            )

            df = df.sort_values(
                "reviewed_at",
                ascending=False
            )

            latest = df.drop_duplicates(
                subset=["claim_id"],
                keep="first"
            )

            show_all = st.checkbox(
                "Show full review history"
            )

            display_df = (
                df if show_all else latest
            ).copy()

            display_df["reviewed_at"] = (
                display_df["reviewed_at"]
                .dt.tz_convert("Asia/Kolkata")
                .dt.strftime("%d-%m-%Y %I:%M %p")
            )

            display_df = display_df.rename(
                columns={
                    "claim_id": "Claim ID",
                    "reviewer_id": "Reviewer",
                    "decision": "Decision",
                    "comments": "Comments",
                    "reviewed_at": "Reviewed At"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

        elif isinstance(history, dict) and "error" in history:

            st.error(history["error"])

        else:
            st.info("No review history available.")