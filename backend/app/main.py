import os
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.analyzer import analyze_code, score_issues
from app.db import get_reviews_collection
from app.llm import ai_review

load_dotenv()

app = FastAPI(title="AI Code Review Bot")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("CORS_ORIGIN", "http://localhost:5173")],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReviewRequest(BaseModel):
    title: str = Field(default="Untitled", max_length=120)
    language: str = Field(default="python", max_length=30)
    code: str = Field(min_length=1, max_length=50_000)


def to_id(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="Invalid review id")


def serialize(doc: dict, include_details: bool = True) -> dict:
    out = {
        "id": str(doc["_id"]),
        "title": doc.get("title", "Untitled"),
        "language": doc.get("language", "python"),
        "score": doc.get("score", 0),
        "created_at": doc["created_at"].isoformat(),
    }
    if include_details:
        out["code"] = doc.get("code", "")
        out["issues"] = doc.get("issues", [])
    return out


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/reviews", status_code=201)
def create_review(req: ReviewRequest):
    if not req.code.strip():
        raise HTTPException(status_code=422, detail="Code cannot be blank")

    issues = analyze_code(req.code, req.language)
    issues += ai_review(req.code, req.language)  # no-op without ANTHROPIC_API_KEY
    score = score_issues(issues)

    doc = {
        "title": req.title,
        "language": req.language,
        "code": req.code,
        "issues": issues,
        "score": score,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        result = get_reviews_collection().insert_one(doc)
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable. Is MongoDB running?")
    doc["_id"] = result.inserted_id
    return serialize(doc)


@app.get("/api/reviews")
def list_reviews(limit: int = 50):
    try:
        docs = (get_reviews_collection()
                .find({}, {"code": 0, "issues": 0})
                .sort("created_at", -1)
                .limit(min(limit, 100)))
        return [serialize(d, include_details=False) for d in docs]
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable. Is MongoDB running?")


@app.get("/api/reviews/{review_id}")
def get_review(review_id: str):
    doc = get_reviews_collection().find_one({"_id": to_id(review_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Review not found")
    return serialize(doc)


@app.delete("/api/reviews/{review_id}", status_code=204)
def delete_review(review_id: str):
    result = get_reviews_collection().delete_one({"_id": to_id(review_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Review not found")
