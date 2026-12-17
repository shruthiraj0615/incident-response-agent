from fastapi import FastAPI

app = FastAPI(title="Incident Response Agent")

@app.get("/")
def home():
    return {
        "message": "Incident Response Agent is Running!"
    }