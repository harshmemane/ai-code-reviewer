from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

# Import models so they register with Base
from app.models.models import PullRequest, Review, ReviewComment