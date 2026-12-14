import sqlite3
from pathlib import Path
from datetime import datetime


# Always store database in the project folder
BASE_DIR = Path(__file__).resolve().parent
DB_NAME = BASE_DIR / "chatbot_data.db"


def initialize_database():
    """Create database and required tables."""

    connection = sqlite3.connect(DB_NAME)

    try:
        cursor = connection.cursor()

        # Feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                response_id TEXT UNIQUE,
                question TEXT,
                answer TEXT,
                rating TEXT,
                created_at TEXT
            )
        """)

        # Unanswered questions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS unanswered_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT,
                similarity REAL,
                created_at TEXT
            )
        """)

        # New table: All questions asked by users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS all_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT,
                similarity REAL,
                source TEXT,
                created_at TEXT
            )
        """)

        # Preserve previously recorded questions.
        # Import feedback questions that are not already present.
        cursor.execute("""
            INSERT INTO all_questions
            (question, similarity, source, created_at)
            SELECT f.question, NULL, NULL, f.created_at
            FROM feedback f
            WHERE NOT EXISTS (
                SELECT 1 FROM all_questions a
                WHERE a.question = f.question
                AND a.created_at = f.created_at
            )
        """)

        # Import previously recorded unanswered questions.
        cursor.execute("""
            INSERT INTO all_questions
            (question, similarity, source, created_at)
            SELECT u.question, u.similarity, NULL, u.created_at
            FROM unanswered_questions u
            WHERE NOT EXISTS (
                SELECT 1 FROM all_questions a
                WHERE a.question = u.question
                AND a.created_at = u.created_at
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_feedback(response_id, question, answer, rating):
    """Save user feedback."""

    connection = sqlite3.connect(DB_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO feedback
            (response_id, question, answer, rating, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            response_id,
            question,
            answer,
            rating,
            datetime.now().isoformat()
        ))

        connection.commit()

    finally:
        connection.close()


def log_unanswered_question(question, similarity):
    """Save unanswered questions."""

    connection = sqlite3.connect(DB_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO unanswered_questions
            (question, similarity, created_at)
            VALUES (?, ?, ?)
        """, (
            question,
            similarity,
            datetime.now().isoformat()
        ))

        connection.commit()

    finally:
        connection.close()


def log_question(question, similarity, source):
    """Save every question asked by a user."""

    connection = sqlite3.connect(DB_NAME)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO all_questions
            (question, similarity, source, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            question,
            similarity,
            source,
            datetime.now().isoformat()
        ))

        connection.commit()

    finally:
        connection.close()