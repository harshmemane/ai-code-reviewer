import hmac
import hashlib
import json
from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.models import PullRequest
from app.services.review_service import run_review
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

router = APIRouter()

def verify_github_signature(payload: bytes, signature: str) -> bool:
    secret   = os.getenv("GITHUB_WEBHOOK_SECRET", "mysecretwebhook")
    expected = "sha256=" + hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


@router.post("/webhook")
async def github_webhook(
    request: Request,
    db     : AsyncSession = Depends(get_db)
):
    # Step 1: Get raw body
    payload = await request.body()

    # Step 2: Verify signature
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_github_signature(payload, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Step 3: Parse JSON
    data   = json.loads(payload)
    action = data.get("action")

    if action not in ["opened", "synchronize"]:
        return {"message": f"Ignoring action: {action}"}

    # Step 4: Extract PR details
    pr_data   = data.get("pull_request", {})
    repo_name = data.get("repository", {}).get("full_name", "")
    pr_number = pr_data.get("number")
    title     = pr_data.get("title", "")
    author    = pr_data.get("user", {}).get("login", "")
    github_id = pr_data.get("id")

    # Step 5: Save PR to database
    pr = PullRequest(
        github_pr_id = github_id,
        repo_name    = repo_name,
        pr_number    = pr_number,
        title        = title,
        author       = author,
        status       = "pending"
    )
    db.add(pr)
    await db.flush()

    print(f"✅ PR #{pr_number} saved — starting review...")

    # Step 6: Run review in background
    # (so GitHub doesn't timeout waiting for response)
    asyncio.create_task(
        run_review(pr.id, repo_name, pr_number, db)
    )

    await db.commit()

    # Step 7: Return immediately to GitHub
    return {
        "message" : "PR received! Review starting...",
        "pr"      : pr_number,
        "repo"    : repo_name,
        "author"  : author
    }