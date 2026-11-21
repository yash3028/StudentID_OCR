# Student ID OCR

## Clone the Repository

Open Git Bash and run:

```bash
git clone https://github.com/yash3028/StudentID_OCR.git
cd ocr
```

## Backend Setup

Open Git Bash:

```bash
cd backend
pip install -r requirements.txt
```

### Start the Backend Server

```bash
uvicorn main:app --reload --port 8000
```

Backend runs at:

- API: http://localhost:8000

## Frontend Setup

Open a **new Git Bash terminal** (keep the backend running):

```bash
cd frontend
pip install -r requirements.txt
```

### Start the Frontend

```bash
streamlit run app.py
```

Frontend runs at:

http://localhost:8501
