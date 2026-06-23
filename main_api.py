from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import google.generativeai as genai
import os
import sqlite3
from datetime import datetime

conn = sqlite3.connect("tasks.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT,
    plan TEXT,
    created_at TEXT
)
""")

conn.commit()

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "TaskRescue AI Backend Running"
    }

@app.get("/generate-plan")
def generate_plan(task: str):

    try:
        response = model.generate_content(
            f"Break down this task into 5 simple steps: {task}"
        )
        plan = response.text

    except Exception:
        plan = "AI limit reached or error occurred, please try again later or upgrade your plan."

    # Save to DB
    cursor.execute(
        "INSERT INTO tasks (task, plan, created_at) VALUES (?, ?, ?)",
        (task, plan, datetime.now().isoformat())
    )
    conn.commit()

    return {
        "plan": plan
    }

@app.get("/history")
def get_history():

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    rows = cursor.fetchall()

    return {
        "history": [
            {
                "id": r[0],
                "task": r[1],
                "plan": r[2],
                "created_at": r[3]
            }
            for r in rows
        ]
    }