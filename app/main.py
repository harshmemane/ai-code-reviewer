from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import engine, get_db
from app.models import Base
from app.models.models import PullRequest, Review, ReviewComment, Severity
from app.routers import webhook

app = FastAPI(
    title       = "AI Code Reviewer",
    description = "Automatically reviews GitHub Pull Requests using AI",
    version     = "1.0.0"
)

app.include_router(webhook.router)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created successfully!")

@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()

@app.get("/")
def home():
    return {"message": "AI Code Reviewer is running! ✅"}

@app.get("/health")
def health():
    return {"status": "healthy"}

# ── METRICS ENDPOINT ─────────────────────────────────
@app.get("/metrics")
async def get_metrics(db: AsyncSession = Depends(get_db)):
    # Total PRs
    total_prs = await db.scalar(
        select(func.count(PullRequest.id))
    )
    # Total issues
    total_issues = await db.scalar(
        select(func.count(ReviewComment.id))
    )
    # Average score
    avg_score = await db.scalar(
        select(func.avg(Review.score))
    )
    # Critical issues
    critical = await db.scalar(
        select(func.count(ReviewComment.id))
        .where(ReviewComment.severity == Severity.CRITICAL)
    )
    # Warning issues
    warning = await db.scalar(
        select(func.count(ReviewComment.id))
        .where(ReviewComment.severity == Severity.WARNING)
    )
    # Info issues
    info = await db.scalar(
        select(func.count(ReviewComment.id))
        .where(ReviewComment.severity == Severity.INFO)
    )

    return {
        "total_prs"      : total_prs or 0,
        "total_issues"   : total_issues or 0,
        "avg_score"      : float(avg_score or 0),
        "critical_issues": critical or 0,
        "warning_issues" : warning or 0,
        "info_issues"    : info or 0
    }

# ── REVIEWS ENDPOINT ─────────────────────────────────
@app.get("/reviews")
async def get_reviews(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review, PullRequest)
        .join(PullRequest)
        .order_by(Review.created_at.desc())
        .limit(20)
    )
    rows = result.all()

    reviews = []
    for review, pr in rows:
        reviews.append({
            "id"          : review.id,
            "pr_number"   : pr.pr_number,
            "repo_name"   : pr.repo_name,
            "author"      : pr.author,
            "score"       : review.score,
            "total_issues": review.total_issues,
            "created_at"  : str(review.created_at)
        })
    return reviews