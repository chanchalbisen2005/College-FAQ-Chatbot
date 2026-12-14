import streamlit as st
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from faq_data import faqs


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

MODEL_NAME = "all-MiniLM-L6-v2"

# Minimum similarity scores
FAQ_THRESHOLD = 0.40
PDF_THRESHOLD = 0.32

NO_ANSWER = (
    "Sorry, I couldn't find a sufficiently relevant answer "
    "in the FAQ database or uploaded PDF documents. "
    "Please try rephrasing your question."
)


# --------------------------------------------------
# 2. LOAD SENTENCE TRANSFORMER MODEL
# --------------------------------------------------

@st.cache_resource
def load_model():
    """Load and cache the sentence transformer model."""

    return SentenceTransformer(MODEL_NAME)


# --------------------------------------------------
# 3. GENERATE FAQ EMBEDDINGS
# --------------------------------------------------

@st.cache_resource
def load_faq_embeddings():
    """Generate embeddings for all FAQ questions."""

    if not faqs:
        return None, None

    model = load_model()

    questions = [
        faq["question"]
        for faq in faqs
    ]

    embeddings = model.encode(
        questions,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return model, embeddings


# --------------------------------------------------
# 4. GENERATE PDF EMBEDDINGS
# --------------------------------------------------

def create_pdf_embeddings(pdf_chunks):
    """Generate embeddings for uploaded PDF content."""

    if not pdf_chunks:
        return None

    model = load_model()

    texts = [
        chunk["text"]
        for chunk in pdf_chunks
    ]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


# --------------------------------------------------
# 5. SEARCH FAQ DATABASE
# --------------------------------------------------

def search_faq(user_embedding):
    """Find the most relevant FAQ answer."""

    if not faqs:
        return None

    _, faq_embeddings = load_faq_embeddings()

    if faq_embeddings is None:
        return None

    scores = cosine_similarity(
        user_embedding,
        faq_embeddings
    )[0]

    best_index = int(np.argmax(scores))

    best_score = float(scores[best_index])

    if best_score < FAQ_THRESHOLD:
        return None

    return {
        "answer": faqs[best_index]["answer"],
        "score": best_score,
        "source": "College FAQ Database"
    }


# --------------------------------------------------
# 6. SEARCH UPLOADED PDF DOCUMENTS
# --------------------------------------------------

def search_pdf(user_embedding, pdf_chunks, pdf_embeddings):
    """Find the most relevant information from PDFs."""

    if not pdf_chunks or pdf_embeddings is None:
        return None

    if len(pdf_chunks) != len(pdf_embeddings):
        raise ValueError(
            "PDF chunks and embeddings do not match."
        )

    scores = cosine_similarity(
        user_embedding,
        pdf_embeddings
    )[0]

    best_index = int(np.argmax(scores))

    best_score = float(scores[best_index])

    if best_score < PDF_THRESHOLD:
        return None

    matched_chunk = pdf_chunks[best_index]

    source_name = matched_chunk.get(
        "source",
        "Uploaded PDF"
    )

    page_number = matched_chunk.get(
        "page",
        "Unknown"
    )

    return {
        "answer": matched_chunk["text"],
        "score": best_score,
        "source": (
            f"PDF: {source_name} | Page: {page_number}"
        )
    }


# --------------------------------------------------
# 7. MAIN ANSWER GENERATION
# --------------------------------------------------

def get_answer(
    user_question,
    pdf_chunks=None,
    pdf_embeddings=None
):
    """
    Find the best answer using FAQ and PDF semantic search.

    Returns:
        answer, similarity_score, source
    """

    user_question = user_question.strip()

    # Empty question validation

    if not user_question:

        return (
            "Please enter a meaningful question.",
            0.0,
            None
        )

    # Basic input validation

    if len(user_question) < 2:

        return (
            "Please enter a more descriptive question.",
            0.0,
            None
        )

    try:

        # Generate question embedding

        model = load_model()

        user_embedding = model.encode(
            [user_question],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Search both knowledge sources

        candidates = []

        faq_result = search_faq(
            user_embedding
        )

        if faq_result is not None:
            candidates.append(faq_result)

        pdf_result = search_pdf(
            user_embedding,
            pdf_chunks,
            pdf_embeddings
        )

        if pdf_result is not None:
            candidates.append(pdf_result)

        # No sufficiently relevant answer

        if not candidates:

            return (
                NO_ANSWER,
                0.0,
                None
            )

        # Select the result with the highest similarity

        best_result = max(
            candidates,
            key=lambda result: result["score"]
        )

        return (
            best_result["answer"],
            best_result["score"],
            best_result["source"]
        )

    except Exception as error:

        print("Chatbot Error:", error)

        return (
            "Something went wrong while processing your question. "
            "Please try again.",
            0.0,
            None
        )