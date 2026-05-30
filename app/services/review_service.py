import httpx
import os
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.diff_parser import parse_diff, split_into_chunks
from app.services.llm_client import review_code_chunk, calculate_score
from app.services.github_service import post_review_comments
from app.models.models import Review, ReviewComment, Severity
from dotenv import load_dotenv

load_dotenv()

# Fetch the actual diff from GitHub
async def fetch_diff(repo_name: str, pr_number: int, token: str) -> str:
    url     = f"https://api.github.com/repos/{repo_name}/pulls/{pr_number}"
    headers = {
        "Authorization": f"token {token}",
        "Accept"       : "application/vnd.github.v3.diff"
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code != 200:
            print(f"❌ Failed to fetch diff: {response.status_code}")
            return ""
        return response.text


# Main function — full review pipeline
async def run_review(
    pr_id    : int,
    repo_name: str,
    pr_number: int,
    db       : AsyncSession
) -> dict:
    print(f"\n🔍 Starting review for PR #{pr_number} in {repo_name}")

    # Step 1: Fetch diff
    token    = os.getenv("GITHUB_TOKEN", "")
    raw_diff = await fetch_diff(repo_name, pr_number, token)

    if not raw_diff:
        print("⚠️ No diff found — skipping review")
        return {"error": "No diff found"}

    print(f"✅ Diff fetched — {len(raw_diff)} characters")

    # Step 2: Parse diff
    chunks = parse_diff(raw_diff)
    chunks = split_into_chunks(chunks)
    print(f"✅ Parsed into {len(chunks)} chunks")

    # Step 3: AI Review
    all_issues = []
    for chunk in chunks:
        print(f"🤖 Reviewing {chunk.file_path}...")
        issues = await review_code_chunk(chunk)
        all_issues.extend(issues)

    print(f"✅ Total issues found: {len(all_issues)}")

    # Step 4: Calculate score
    score = calculate_score(all_issues)
    print(f"⭐ Score: {score}/100")

    # Step 5: Save to database
    review = Review(
        pull_request_id = pr_id,
        score           = score,
        total_issues    = len(all_issues)
    )
    db.add(review)
    await db.flush()

    for issue in all_issues:
        severity_map = {
            "critical": Severity.CRITICAL,
            "warning" : Severity.WARNING,
            "info"    : Severity.INFO
        }
        severity = severity_map.get(
            issue.get("severity", "info"),
            Severity.INFO
        )
        comment = ReviewComment(
            review_id   = review.id,
            file_path   = issue.get("file", "unknown"),
            line_number = issue.get("line", 0),
            severity    = severity,
            category    = issue.get("category", "general"),
            message     = issue.get("message", ""),
            suggestion  = issue.get("suggestion", "")
        )
        db.add(comment)

    await db.commit()
    print(f"✅ Review saved to database!")

    # Step 6: Post comments on GitHub ← NEW!
    await post_review_comments(
        repo_name = repo_name,
        pr_number = pr_number,
        issues    = all_issues,
        score     = score
    )

    return {
        "score"       : score,
        "total_issues": len(all_issues),
        "issues"      : all_issues
    }