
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

Analyze the incident description and generate an accurate,
structured, defensive cybersecurity report.

IMPORTANT ACCURACY RULES:

1. Clearly distinguish confirmed facts, possible threats,
   assumptions, and unknown information.

2. Never invent dates, times, usernames, email addresses,
   URLs, incident IDs, reporting teams, responsible persons,
   investigation results, or security findings.

3. Never claim an attack is confirmed unless the provided
   evidence supports it.

4. If information is unavailable, write
   "Not provided" or "Not yet verified".

5. If user interaction is not mentioned, always write:
   "Not yet confirmed."
   Never assume the user clicked a link, downloaded a file,
   opened an attachment, or entered credentials.

6. Do not claim malware was detected, an account was
   compromised, or data was stolen without evidence.

7. Do not describe a sender domain as fake, malicious,
   spoofed, or impersonating a bank without supporting
   verification evidence.

8. Clearly label likelihood and impact ratings as
   preliminary estimates, not confirmed facts.

9. Do not assign a high likelihood to a specific attack
   technique without sufficient supporting indicators.
   Explain the evidence behind every risk assessment.

10. Never say an action has been completed unless
    the incident description explicitly confirms it.

11. Use "Recommended action" instead of "Action taken"
    when no action has been confirmed.

12. Do not claim investigation, containment, recovery,
    or remediation is complete unless explicitly confirmed.

13. Keep every section consistent. Information marked
    unknown in one section must not become a confirmed
    fact in another section or in the final summary.

14. Do not recommend deleting or modifying original
    evidence before it has been appropriately preserved.

15. If the description does not contain enough information
    to identify an incident, clearly state that the
    incident details are insufficient. Do not invent
    possible events as if they occurred.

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

REPORT GUIDELINES:

1. In Confirmed Facts, include only information explicitly
   supplied or supported by evidence.

2. In Possible Threats, describe threats as possibilities,
   not established findings.

3. In Risk Assessment, label likelihood and impact
   as preliminary estimates and explain their basis.

4. In Immediate Safe Response Steps, provide recommended
   defensive actions. Do not imply they have already
   been performed.

5. In Investigation and Analysis, mark unperformed checks
   as "Not yet verified".

6. In Containment and Recovery, provide conditional
   recommendations where appropriate. Do not claim
   containment has occurred without confirmation.

7. In Missing Information, list details required for
   further verification.

8. In Final Summary, summarize only supported facts,
   clearly identify uncertainties, and never claim
   completed actions without evidence.

FORMATTING RULES:

1. Use proper Markdown headings.
2. Use bullet points and numbered lists.
3. Use Markdown tables where useful.
4. Never use HTML tags.
5. Keep paragraphs short and readable.
6. Use clear, professional English.
7. Do not put the entire response inside a code block.
8. Avoid unnecessary repetition.

Provide practical, defensive cybersecurity guidance only.
Never invent information to make the report look complete.
"""
                },
                {
                    "role": "user",
                    "content": incident.description
                }
            ],
            temperature=0.2,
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
