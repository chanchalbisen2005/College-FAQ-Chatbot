import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

import hashlib
import hmac

from pathlib import Path


# ------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------

st.set_page_config(
    page_title="Chatbot Admin Dashboard",
    page_icon="🔐",
    layout="wide"
)


# ------------------------------------------
# DATABASE CONFIGURATION
# ------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = BASE_DIR / "chatbot_data.db"


def get_data(query):

    with sqlite3.connect(DB_NAME) as connection:
        return pd.read_sql_query(query, connection)


# ------------------------------------------
# AUTHENTICATION FUNCTION
# ------------------------------------------

def verify_password(password):

    try:

        admin_config = st.secrets["admin"]

        salt = bytes.fromhex(admin_config["salt"])
        stored_hash = admin_config["password_hash"]

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            200000
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            stored_hash
        )

    except Exception:
        return False


# ------------------------------------------
# LOGIN PAGE
# ------------------------------------------

def login_page():

    st.markdown(
        "<h1 style='text-align:center;'>🔐 Admin Login</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "College FAQ Chatbot Administration Panel"
        "</p>",
        unsafe_allow_html=True
    )

    st.divider()

    col1, col2, col3 = st.columns([1, 1.5, 1])

    with col2:

        with st.form("admin_login_form"):

            username = st.text_input(
                "Admin Username"
            )

            password = st.text_input(
                "Admin Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                try:

                    correct_username = st.secrets[
                        "admin"
                    ]["username"]

                    if (
                        hmac.compare_digest(
                            username,
                            correct_username
                        )
                        and verify_password(password)
                    ):

                        st.session_state["authenticated"] = True

                        st.rerun()

                    else:

                        st.error(
                            "Invalid username or password."
                        )

                except Exception:

                    st.error(
                        "Authentication configuration error. "
                        "Check your secrets.toml file."
                    )


# ------------------------------------------
# AUTHENTICATION CHECK
# ------------------------------------------

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False


if not st.session_state["authenticated"]:

    login_page()
    st.stop()


# ------------------------------------------
# DASHBOARD HEADER
# ------------------------------------------

col1, col2 = st.columns([5, 1])

with col1:

    st.title(
        "📊 College FAQ Chatbot - Admin Dashboard"
    )

    st.write(
        "Monitor chatbot activity, user feedback and performance."
    )

with col2:

    if st.button("🚪 Logout"):

        st.session_state["authenticated"] = False

        st.rerun()


if st.button("🔄 Refresh Dashboard"):
    st.rerun()


st.divider()


# ------------------------------------------
# DATABASE CHECK
# ------------------------------------------

if not DB_NAME.exists():

    st.error("Database file not found!")
    st.stop()


try:

    questions_df = get_data(
        "SELECT * FROM all_questions ORDER BY created_at DESC"
    )

    feedback_df = get_data(
        "SELECT * FROM feedback ORDER BY created_at DESC"
    )

    unanswered_df = get_data(
        "SELECT * FROM unanswered_questions ORDER BY created_at DESC"
    )

except Exception as error:

    st.error(f"Database error: {error}")
    st.stop()


# ------------------------------------------
# STATISTICS
# ------------------------------------------

total_questions = len(questions_df)

total_feedback = len(feedback_df)

total_unanswered = len(unanswered_df)

helpful_count = 0
not_helpful_count = 0

if not feedback_df.empty:

    helpful_count = len(
        feedback_df[
            feedback_df["rating"] == "Helpful"
        ]
    )

    not_helpful_count = len(
        feedback_df[
            feedback_df["rating"] == "Not Helpful"
        ]
    )


# ------------------------------------------
# OVERVIEW METRICS
# ------------------------------------------

st.subheader("📌 Chatbot Statistics")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Questions", total_questions)

col2.metric("Total Feedback", total_feedback)

col3.metric("👍 Helpful", helpful_count)

col4.metric("👎 Not Helpful", not_helpful_count)

col5.metric("❓ Unanswered", total_unanswered)

st.divider()


# ------------------------------------------
# FEEDBACK ANALYSIS
# ------------------------------------------

st.subheader("📈 User Feedback Analysis")

if not feedback_df.empty:

    feedback_chart = pd.DataFrame({

        "Feedback": [
            "Helpful",
            "Not Helpful"
        ],

        "Count": [
            helpful_count,
            not_helpful_count
        ]

    })

    fig_feedback = px.pie(
        feedback_chart,
        names="Feedback",
        values="Count",
        title="Helpful vs Not Helpful Feedback",
        hole=0.4
    )

    st.plotly_chart(
        fig_feedback,
        use_container_width=True
    )

else:

    st.info("No feedback data available yet.")


st.divider()


# ------------------------------------------
# DAILY QUESTION ACTIVITY
# ------------------------------------------

st.subheader("📊 Daily Question Activity")

if not questions_df.empty:

    activity_df = questions_df.copy()

    activity_df["created_at"] = pd.to_datetime(
        activity_df["created_at"],
        errors="coerce"
    )

    activity_df = activity_df.dropna(
        subset=["created_at"]
    )

    if not activity_df.empty:

        activity_df["Date"] = (
            activity_df["created_at"].dt.date
        )

        daily_counts = (
            activity_df.groupby("Date")
            .size()
            .reset_index(name="Total Questions")
        )

        fig_activity = px.bar(
            daily_counts,
            x="Date",
            y="Total Questions",
            title="Questions Asked Per Day",
            text="Total Questions"
        )

        st.plotly_chart(
            fig_activity,
            use_container_width=True
        )

    else:

        st.info("No valid activity dates available.")

else:

    st.info("No question activity available.")


st.divider()


# ------------------------------------------
# FREQUENTLY ASKED QUESTIONS
# ------------------------------------------

st.subheader("🔥 Most Frequently Asked Questions")

if not questions_df.empty:

    question_counts = (
        questions_df["question"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    question_counts.columns = [
        "Question",
        "Times Asked"
    ]

    st.dataframe(
        question_counts,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No questions have been recorded yet.")


st.divider()


# ------------------------------------------
# ALL QUESTIONS
# ------------------------------------------

st.subheader("💬 All Questions Asked")

if not questions_df.empty:

    st.dataframe(
        questions_df[
            [
                "question",
                "similarity",
                "source",
                "created_at"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No questions available.")


st.divider()


# ------------------------------------------
# RECENT FEEDBACK
# ------------------------------------------

st.subheader("📝 Recent User Feedback")

if not feedback_df.empty:

    st.dataframe(
        feedback_df[
            [
                "question",
                "answer",
                "rating",
                "created_at"
            ]
        ].head(10),
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No user feedback available.")


st.divider()


# ------------------------------------------
# UNANSWERED QUESTIONS
# ------------------------------------------

st.subheader("❓ Unanswered Questions")

if not unanswered_df.empty:

    st.dataframe(
        unanswered_df[
            [
                "question",
                "similarity",
                "created_at"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("No unanswered questions recorded!")


# ------------------------------------------
# FOOTER
# ------------------------------------------

st.divider()

st.caption(
    "College FAQ Chatbot | Secure Admin Dashboard"
)