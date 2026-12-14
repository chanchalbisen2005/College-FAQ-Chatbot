# College FAQ Chatbot

An intelligent, interactive college FAQ chatbot built using Python and Streamlit. It uses semantic similarity to understand student questions and retrieve relevant answers from a predefined FAQ dataset. It also supports PDF-based question answering.

## Features

- **Semantic Search:** Understands the meaning of questions using Sentence Transformers.
- **FAQ Question Answering:** Retrieves relevant answers from a predefined FAQ dataset.
- **PDF Upload:** Extracts and processes text from uploaded PDF documents.
- **Context-Aware Follow-ups:** Supports contextual follow-up questions.
- **Similarity-Based Matching:** Filters irrelevant matches using similarity thresholds.
- **User Feedback:** Allows users to rate chatbot responses.
- **Unanswered Question Tracking:** Records questions the chatbot cannot answer.
- **SQLite Database:** Stores feedback and question activity.
- **Admin Dashboard:** Displays usage statistics and feedback analytics.
- **Admin Authentication:** Protects access to the dashboard.
- **Conversation History:** Maintains chat history.
- **Export Options:** Downloads conversation history as PDF or TXT.

## Screenshots

### Chatbot Interface
![Chatbot Home](screenshots/chatbot_home.png)

### Chatbot Response
![Chatbot Response](screenshots/chatbot_response.png)

### Admin Dashboard
![Admin Dashboard](screenshots/admin_dashboard.png)

## Technologies Used

- Python
- Streamlit
- Sentence Transformers
- Scikit-learn
- PyTorch
- NumPy
- Pandas
- SQLite
- PyPDF
- ReportLab
- Plotly

## Project Structure

```text
CodeAlpha_FAQChatbot/
|
|-- screenshots/
|   |-- chatbot_home.png
|   |-- chatbot_response.png
|   |-- admin_dashboard.png
|
|-- .streamlit/
|-- app.py
|-- admin_dashboard.py
|-- chatbot.py
|-- database.py
|-- faq_data.py
|-- pdf_processor.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CodeAlpha_FAQChatbot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure admin credentials

Create a local `.streamlit/secrets.toml` file and configure the admin credentials required by the application.

Do not upload this file or expose your credentials on GitHub.

### 6. Run the chatbot

```bash
streamlit run app.py
```

### 7. Run the admin dashboard

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run admin_dashboard.py
```

## Developer

**Chanchal Bisen**

B.Tech – Artificial Intelligence

## Project Context

Developed as part of the CodeAlpha Internship.