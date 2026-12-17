
from database import engine, Base, SessionLocal
import models
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="Incident Response Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://incident-response-frontend.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


class Incident(BaseModel):
    description: str = Field(..., min_length=1)

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value: str):
        if not value.strip():
            raise ValueError("Description cannot be empty or whitespace")
        return value.strip()


@app.get("/")
def home():
    return {
        "message": "Incident Response Agent is Running!"
    }


@app.post("/incident")
def analyze_incident(incident: Incident):
    db = SessionLocal()

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": """
You are a professional Cybersecurity Incident Response Assistant.

Analyze the incident and provide a clear, structured report.

Formatting rules:
1. Use proper Markdown headings (#, ##, ###).
2. Use bullet points and numbered lists where appropriate.
3. Use proper Markdown tables with header and separator rows.
4. NEVER use HTML tags such as <br>, <div>, or <p>.
5. NEVER escape Markdown characters unnecessarily.
6. Do not put the entire response inside a code block.
7. Keep paragraphs short and readable.
8. Use clear, professional English.

Include these sections:
- Incident Overview
- Threat Assessment
- Immediate Safe Response Steps
- Investigation and Analysis
- Containment and Recovery
- Remediation and Prevention
- Lessons Learned
- Final Summary

Give practical, defensive cybersecurity guidance only.
Do not assume credentials were compromised unless the incident description confirms it.
"""
                },
                {
                    "role": "user",
                    "content": incident.description
                }
            ],
            temperature=0.3,
        )

        analysis = response.choices[0].message.content

        new_incident = models.Incident(
            description=incident.description,
            analysis=analysis
        )

        db.add(new_incident)
        db.commit()
        db.refresh(new_incident)

        return {
            "id": new_incident.id,
            "description": new_incident.description,
            "analysis": new_incident.analysis
        }

    finally:
        db.close()


@app.get("/incidents")
def get_incidents():
    db = SessionLocal()

    try:
        incidents = db.query(models.Incident).all()
        return incidents

    finally:
        db.close()


@app.get("/incident/{incident_id}")
def get_incident(incident_id: int):
    db = SessionLocal()

    try:
        incident = db.query(models.Incident).filter(
            models.Incident.id == incident_id
        ).first()

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found"
            )

        return incident

    finally:
        db.close()
