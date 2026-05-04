from fastapi import FastAPI
from pydantic import BaseModel
from email_agent import generate_cold_email
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class LeadInput(BaseModel):
    name: str
    bio: str
    company: str

@app.post("/generate-email")
async def generate_email(data: LeadInput):
    email = generate_cold_email(data.name, data.bio, data.company)
    return {"email": email}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)