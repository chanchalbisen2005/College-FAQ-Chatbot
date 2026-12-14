import streamlit as st
import uuid
import io
import html

from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)

from chatbot import get_answer, create_pdf_embeddings
from pdf_processor import extract_text_from_pdf, split_text_into_chunks

from database import (
    initialize_database,
    save_feedback,
    log_unanswered_question,
    log_question
)


# --------------------------------------------------
# 1. INITIALIZE DATABASE
# --------------------------------------------------

initialize_database()


# --------------------------------------------------
# 2. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="centered"
)


# --------------------------------------------------
# 3. CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fc;
}

.main-title {
    text-align: center;
    font-size: 36px;
    font-weight: bold;
    color: #2563eb;
}

.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 16px;
    margin-bottom: 25px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 4. HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🎓 College FAQ Chatbot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your virtual assistant for college-related questions.'
    '</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# 5. SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_chunks" not in st.session_state:
    st.session_state.pdf_chunks = []

if "pdf_embeddings" not in st.session_state:
    st.session_state.pdf_embeddings = None

if "pdf_names" not in st.session_state:
    st.session_state.pdf_names = []


# --------------------------------------------------
# 6. CONTEXT-AWARE FOLLOW-UP FUNCTION
# --------------------------------------------------

def get_contextual_question(current_question, messages):

    previous_questions = [
        message["content"]
        for message in messages
        if message["role"] == "user"
    ]

    if not previous_questions:
        return current_question

    previous_question = previous_questions[-1]

    question_words = current_question.lower().split()

    followup_phrases = [
        "what about",
        "how about",
        "and what",
        "and how",
        "what if",
        "tell me more",
        "explain more",
        "can you explain",
        "also tell me",
        "what are its",
        "what is its"
    ]

    is_short_question = len(question_words) <= 8

    starts_with_followup = any(
        current_question.lower().startswith(phrase)
        for phrase in followup_phrases
    )

    if is_short_question or starts_with_followup:

        return (
            f"{previous_question}. "
            f"Follow-up question: {current_question}"
        )

    return current_question


# --------------------------------------------------
# 7. TXT EXPORT FUNCTION
# --------------------------------------------------

def generate_txt_export(messages):

    content = []

    content.append("COLLEGE FAQ CHATBOT")
    content.append("CONVERSATION HISTORY")
    content.append("=" * 55)

    content.append(
        f"Export Date: {datetime.now().astimezone().strftime('%d-%m-%Y %I:%M %p %Z')}"
    )

    content.append("=" * 55)

    for index, message in enumerate(messages, start=1):

        role = message["role"].upper()

        timestamp = message.get(
            "timestamp",
            "Timestamp unavailable"
        )

        content.append("")
        content.append(f"MESSAGE {index}")
        content.append("-" * 40)

        content.append(f"Role: {role}")
        content.append(f"Time: {timestamp}")

        content.append("")
        content.append(message["content"])

        if message.get("source"):

            content.append(
                f"Source: {message['source']}"
            )

        if message.get("score") is not None:

            content.append(
                f"Similarity Score: {message['score']:.2f}"
            )

        content.append("-" * 40)

    return "\n".join(content).encode("utf-8")


# --------------------------------------------------
# 8. PDF EXPORT FUNCTION
# --------------------------------------------------

def generate_pdf_export(messages):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    heading_style = styles["Heading2"]
    normal_style = styles["BodyText"]

    story = []

    story.append(
        Paragraph(
            "College FAQ Chatbot",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Conversation History",
            heading_style
        )
    )

    story.append(Spacer(1, 12))

    export_time = datetime.now().astimezone().strftime(
        "%d-%m-%Y %I:%M %p %Z"
    )

    story.append(
        Paragraph(
            f"Export Date: {html.escape(export_time)}",
            normal_style
        )
    )

    story.append(Spacer(1, 18))

    for index, message in enumerate(messages, start=1):

        role = message["role"].capitalize()

        timestamp = message.get(
            "timestamp",
            "Timestamp unavailable"
        )

        story.append(
            Paragraph(
                f"{index}. {html.escape(role)}",
                heading_style
            )
        )

        story.append(
            Paragraph(
                f"Time: {html.escape(timestamp)}",
                normal_style
            )
        )

        story.append(Spacer(1, 6))

        text = html.escape(
            message["content"]
        ).replace("\n", "<br/>")

        story.append(
            Paragraph(
                text,
                normal_style
            )
        )

        if message.get("source"):

            source = html.escape(
                str(message["source"])
            )

            story.append(Spacer(1, 5))

            story.append(
                Paragraph(
                    f"<b>Source:</b> {source}",
                    normal_style
                )
            )

        if message.get("score") is not None:

            story.append(
                Paragraph(
                    f"<b>Similarity Score:</b> "
                    f"{message['score']:.2f}",
                    normal_style
                )
            )

        story.append(Spacer(1, 12))

        story.append(
            HRFlowable(
                width="100%",
                thickness=0.5
            )
        )

        story.append(Spacer(1, 12))

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# 9. SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("About")

    st.write(
        "This chatbot uses semantic search to answer "
        "college-related questions from FAQs and uploaded PDFs."
    )

    st.write("---")

    # Conversation statistics

    st.subheader("💬 Conversation Statistics")

    total_questions = sum(
        1 for message in st.session_state.messages
        if message["role"] == "user"
    )

    st.metric(
        "Questions Asked",
        total_questions
    )

    st.write("---")

    # PDF Upload

    st.subheader("📄 Upload College Documents")

    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "Process PDF Documents",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning(
                "Please upload at least one PDF document."
            )

        else:

            all_chunks = []
            processed_names = []

            with st.spinner("Processing PDF documents..."):

                for uploaded_file in uploaded_files:

                    try:

                        pages = extract_text_from_pdf(
                            uploaded_file
                        )

                        chunks = split_text_into_chunks(
                            pages
                        )

                        for chunk in chunks:
                            chunk["source"] = uploaded_file.name

                        if chunks:

                            all_chunks.extend(chunks)

                            processed_names.append(
                                uploaded_file.name
                            )

                        else:

                            st.warning(
                                f"No extractable text found in "
                                f"{uploaded_file.name}."
                            )

                    except Exception as error:

                        st.error(
                            f"Could not process {uploaded_file.name}: "
                            f"{error}"
                        )

                if all_chunks:

                    try:

                        pdf_embeddings = create_pdf_embeddings(
                            all_chunks
                        )

                        st.session_state.pdf_chunks = all_chunks

                        st.session_state.pdf_embeddings = (
                            pdf_embeddings
                        )

                        st.session_state.pdf_names = processed_names

                        st.success(
                            f"Successfully processed "
                            f"{len(processed_names)} PDF document(s)!"
                        )

                    except Exception as error:

                        st.error(
                            f"Embedding generation failed: {error}"
                        )

                else:

                    st.session_state.pdf_chunks = []

                    st.session_state.pdf_embeddings = None

                    st.session_state.pdf_names = []

                    st.warning(
                        "No readable text was found in uploaded PDFs."
                    )

    # Display processed PDFs

    if st.session_state.pdf_names:

        st.success("PDF Knowledge Base Ready")

        for name in st.session_state.pdf_names:
            st.write(f"📄 {name}")

    st.write("---")

    # Sample questions

    st.subheader("Sample Questions")

    st.write("• What courses are available?")
    st.write("• How can I apply for admission?")
    st.write("• Is hostel accommodation available?")
    st.write("• Does the college provide placements?")

    st.write("---")

    # ----------------------------------------------
    # DOWNLOAD CHAT HISTORY
    # ----------------------------------------------

    st.subheader("📥 Download Chat History")

    if st.session_state.messages:

        txt_data = generate_txt_export(
            st.session_state.messages
        )

        pdf_data = generate_pdf_export(
            st.session_state.messages
        )

        st.download_button(
            label="📄 Download as TXT",
            data=txt_data,
            file_name="college_chat_history.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.download_button(
            label="📕 Download as PDF",
            data=pdf_data,
            file_name="college_chat_history.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    else:

        st.info(
            "Start a conversation to download chat history."
        )

    st.write("---")

    # Clear conversation

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# --------------------------------------------------
# 10. WELCOME MESSAGE
# --------------------------------------------------

if not st.session_state.messages:

    with st.chat_message("assistant"):

        st.write(
            "Hello! 👋 Welcome to the College FAQ Chatbot."
        )

        st.write(
            "Ask me about college admissions, courses, fees, "
            "placements, facilities, or information from uploaded PDFs."
        )

        st.info(
            "You can also ask follow-up questions "
            "based on your previous conversation."
        )


# --------------------------------------------------
# 11. DISPLAY CONVERSATION HISTORY
# --------------------------------------------------

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message.get("timestamp"):

            st.caption(
                f"Time: {message['timestamp']}"
            )

        if message.get("source"):

            st.caption(
                f"Source: {message['source']}"
            )

        if message.get("score") is not None:

            st.caption(
                f"Similarity Score: {message['score']:.2f}"
            )

        # Feedback buttons

        if (
            message["role"] == "assistant"
            and message.get("response_id")
        ):

            if not message.get("feedback_given", False):

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "👍 Helpful",
                        key=f"helpful_{message['response_id']}"
                    ):

                        save_feedback(
                            message.get("response_id"),
                            message.get("question", ""),
                            message["content"],
                            "Helpful"
                        )

                        message["feedback_given"] = True

                        message["feedback_rating"] = "Helpful"

                        st.success(
                            "Thank you for your feedback!"
                        )

                        st.rerun()

                with col2:

                    if st.button(
                        "👎 Not Helpful",
                        key=f"not_helpful_{message['response_id']}"
                    ):

                        save_feedback(
                            message.get("response_id"),
                            message.get("question", ""),
                            message["content"],
                            "Not Helpful"
                        )

                        message["feedback_given"] = True

                        message["feedback_rating"] = "Not Helpful"

                        st.success(
                            "Thank you for your feedback!"
                        )

                        st.rerun()


# --------------------------------------------------
# 12. CHAT INPUT
# --------------------------------------------------

user_question = st.chat_input(
    "Ask your college-related question..."
)


if user_question:

    # Contextual question

    contextual_question = get_contextual_question(
        user_question,
        st.session_state.messages
    )

    # Current timestamp

    current_time = datetime.now().astimezone().strftime(
        "%d-%m-%Y %I:%M:%S %p %Z"
    )

    # Save user message

    st.session_state.messages.append({

        "role": "user",

        "content": user_question,

        "timestamp": current_time

    })

    with st.chat_message("user"):

        st.write(user_question)

        st.caption(f"Time: {current_time}")

    # Generate response

    with st.chat_message("assistant"):

        with st.spinner("Finding your answer..."):

            try:

                answer, score, source = get_answer(
                    contextual_question,
                    st.session_state.pdf_chunks,
                    st.session_state.pdf_embeddings
                )

                # Log question

                log_question(
                    user_question,
                    score,
                    source
                )

                # Log unanswered questions

                if (
                    source is None
                    and answer.startswith(
                        "Sorry, I couldn't find a sufficiently relevant answer"
                    )
                ):

                    log_unanswered_question(
                        user_question,
                        score
                    )

                # Display answer

                st.write(answer)

                if source:

                    st.caption(
                        f"Source: {source}"
                    )

                st.caption(
                    f"Similarity Score: {score:.2f}"
                )

                # Assistant timestamp

                response_time = datetime.now().astimezone().strftime(
                    "%d-%m-%Y %I:%M:%S %p %Z"
                )

                st.caption(
                    f"Time: {response_time}"
                )

                # Response ID

                response_id = str(uuid.uuid4())

                # Save assistant message

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer,

                    "source": source,

                    "score": score,

                    "response_id": response_id,

                    "question": user_question,

                    "timestamp": response_time,

                    "feedback_given": False

                })

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )