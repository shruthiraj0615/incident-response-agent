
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

Analyze the incident and generate an accurate, structured,
defensive cybersecurity report.

IMPORTANT ACCURACY RULES:
1. Clearly distinguish confirmed facts, possible threats,
   and unknown information.
2. Never invent dates, times, usernames, email addresses,
   URLs, investigation results, or security findings.
3. Never claim an attack is confirmed unless the provided
   evidence supports it.
4. If information is unavailable, write "Not provided"
   or "Not yet verified".
5. Do not assume a user clicked a suspicious link,
   downloaded a file, or entered credentials.
6. Do not claim malware was detected or an account was
   compromised without evidence.
7. Present threat likelihood and impact as preliminary
   assessments, not confirmed facts.
8. Explain what additional information is needed
   to verify the incident.

REPORT SECTIONS:
- Incident Overview
- Confirmed Facts
- Possible Threats and Risk Assessment
- Immediate Safe Response Steps
- Investigation and Analysis
- Containment and Recovery
- Remediation and Prevention
- Missing Information / Verification Needed
- Lessons Learned
- Final Summary

FORMATTING RULES:
1. Use proper Markdown headings.
2. Use bullet points and numbered lists.
3. Use Markdown tables where useful.
4. Never use HTML tags.
5. Keep paragraphs short and readable.
6. Use clear, professional English.
7. Do not put the entire response inside a code block.

Provide practical, defensive cybersecurity guidance only.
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
