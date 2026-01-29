# Resume Builder AI 🚀

An AI-powered resume builder that helps you create professional resumes from scratch or by extracting information from your existing PDF resume. Built with **FastAPI**, **Streamlit**, and **LangGraph**.

## ✨ Features

- 📑 **PDF Extraction**: Upload your current resume and let AI extract your details automatically.
- ✍️ **Build from Scratch**: Input your details manually to generate a fresh resume.
- 🤖 **AI-Powered Refinement**: Uses advanced LLMs (via Groq/LangChain) to polish and structure your professional experience.
- 📄 **PDF Generation**: Download your refined resume in a clean, professional PDF format.
- 🔄 **Graph-Based Logic**: Powered by LangGraph for robust and stateful processing flows.

## 🛠️ Tech Stack

- **Backend**: FastAPI, LangGraph, LangChain, Pydantic, PyPDF
- **Frontend**: Streamlit
- **AI/LLM**: Groq (Llama 3), LangChain Groq Integration
- **Formatting**: markdown2, fpdf2

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- A Groq API Key (Sign up at [console.groq.com](https://console.groq.com/))

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Manish-181623/resume-builder.git
   cd resume-builder
   ```

2. **Create a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the root directory:
   ```env
   GROQ_API_KEY=your_actual_api_key_here
   ```

### Running the Application

You can use the provided startup script to run both the backend and frontend simultaneously:

```bash
chmod +x run.sh
./run.sh
```

- **Frontend**: [http://localhost:8501](http://localhost:8501)
- **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 📁 Project Structure

```text
├── backend/            # FastAPI server and AI logic
│   └── app/
│       ├── graph.py     # LangGraph workflow definition
│       ├── main.py      # FastAPI entry point
│       ├── models.py    # Pydantic models
│       └── utils.py     # PDF and Text processing utilities
├── frontend/           # Streamlit application
│   ├── app.py          # Main UI entry point
│   └── utils.py        # API communication wrappers
├── requirements.txt    # Project dependencies
├── .gitignore          # Git ignore rules
└── run.sh              # Orchestration script
```

## 📝 License

This project is open-source and available under the MIT License.
