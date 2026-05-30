from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models import Base
import enum

# Severity levels for code issues
class Severity(str, enum.Enum):
    CRITICAL = "critical"
    WARNING  = "warning"
    INFO     = "info"

# Table 1: stores every Pull Request we receive
class PullRequest(Base):
    __tablename__ = "pull_requests"

    id            : Mapped[int]      = mapped_column(Integer, primary_key=True)
    github_pr_id  : Mapped[int]      = mapped_column(BigInteger, unique=True)
    repo_name     : Mapped[str]      = mapped_column(String(255))
    pr_number     : Mapped[int]      = mapped_column(Integer)
    title         : Mapped[str]      = mapped_column(String(500))
    author        : Mapped[str]      = mapped_column(String(255))
    status        : Mapped[str]      = mapped_column(String(50), default="pending")
    created_at    : Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # One PR can have many reviews
    reviews: Mapped[list["Review"]] = relationship(back_populates="pull_request")


# Table 2: stores each AI review for a PR
class Review(Base):
    __tablename__ = "reviews"

    id             : Mapped[int]      = mapped_column(Integer, primary_key=True)
    pull_request_id: Mapped[int]      = mapped_column(ForeignKey("pull_requests.id"))
    score          : Mapped[int]      = mapped_column(Integer, default=0)
    total_issues   : Mapped[int]      = mapped_column(Integer, default=0)
    created_at     : Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Links back to PR
    pull_request: Mapped["PullRequest"]       = relationship(back_populates="reviews")
    # One review has many comments
    comments    : Mapped[list["ReviewComment"]] = relationship(back_populates="review")


# Table 3: stores individual code comments from AI
class ReviewComment(Base):
    __tablename__ = "review_comments"

    id         : Mapped[int]      = mapped_column(Integer, primary_key=True)
    review_id  : Mapped[int]      = mapped_column(ForeignKey("reviews.id"))
    file_path  : Mapped[str]      = mapped_column(String(500))
    line_number: Mapped[int]      = mapped_column(Integer)
    severity   : Mapped[Severity] = mapped_column(Enum(Severity))
    category   : Mapped[str]      = mapped_column(String(100))
    message    : Mapped[str]      = mapped_column(Text)
    suggestion : Mapped[str]      = mapped_column(Text)
    created_at : Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Links back to review
    review: Mapped["Review"] = relationship(back_populates="comments")