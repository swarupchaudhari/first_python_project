
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import JSONResponse
import ollama
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="Ollama AI API",
    description="FastAPI application with API key authentication and credit limits",
    version="1.0.0"
)

# API key and initial credits
API_KEY = os.getenv("API_KEY")

if not API_KEY:
    raise ValueError("API_KEY is missing in .env file")

API_KEY_CREDITS = {
    API_KEY: 5
}

# Verify API key and check credits
def verify_api_key(x_api_key: str = Header(default=None)):

    credits = API_KEY_CREDITS.get(x_api_key, 0)

    if credits <= 0:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key or no credits remaining"
        )

    return x_api_key


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to Ollama AI API",
        "status": "Running"
    }


# Check remaining credits
@app.get("/credits")
def check_credits(
    x_api_key: str = Header(default=None)
):
    if x_api_key not in API_KEY_CREDITS:
        raise HTTPException(
            status_code=401,
            detail="Invalid API Key"
        )

    return {
        "remaining_credits": API_KEY_CREDITS[x_api_key]
    }


# Generate AI response
@app.post("/generate")
def generate(
    prompt: str,
    x_api_key: str = Depends(verify_api_key)
):
    try:
        # Deduct one credit
        API_KEY_CREDITS[x_api_key] -= 1

        # Generate response using Ollama
        response = ollama.chat(
            model="mistral",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return {
            "response": response["message"]["content"],
            "remaining_credits": API_KEY_CREDITS[x_api_key]
        }

    except Exception as e:
        # Refund credit if generation fails
        API_KEY_CREDITS[x_api_key] += 1

        raise HTTPException(
            status_code=500,
            detail=f"AI generation failed: {str(e)}"
        )
