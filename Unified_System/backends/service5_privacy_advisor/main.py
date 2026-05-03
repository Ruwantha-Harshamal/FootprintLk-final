import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

print("🚀 Starting Privacy Advisor API...")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from modules.pipeline import Pipeline

print("📦 Loading modules and pipeline...")

app = FastAPI(title="Privacy Advisor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = Pipeline()
print("✅ Pipeline ready")

class AnalyzeRequest(BaseModel):
    tags: List[str]
    impersonate: bool = False
    img_exposed: bool = False
    platform: str = ""
    description: str = ""

@app.post("/analyze")
@app.post("/api/advisor/analyze")
def analyze(req: AnalyzeRequest):
    result = pipeline.run(
        tags=req.tags,
        impersonate=req.impersonate,
        img_exposed=req.img_exposed,
        platform=req.platform,
        description=req.description
    )
    return result

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Privacy Advisor API is running"}
