import re

from sqlalchemy.orm import Session

from celery_worker import celery
from database import SessionLocal
from models import Category, Article, ArticleStatus

CATEGORY_KEYWORDS = {
    "automotive": ("automotive", "vehicle", "vehicles", "car", "cars", "ev"),
    "technology": ("software", "technology", "ai", "computer", "computers"),
    "healthcare": ("healthcare", "hospital", "medical", "medicine", "drug"),
    "finance": ("bank", "banking", "loan", "stock", "stocks", "insurance"),
    "business": ("investment", "invest", "company", "revenue", "acquisition"),
}


def classify_article(db: Session, title: str, content: str):
    """
    checking if title or content contains any above words or not. if has then give categories accordingly.
    :param title:
    :param content:
    :return:
    """
    words = set(re.findall(r"\b\w+\b", f"{title} {content}".casefold()))

    categories = set(db.query(Category).all())
    for category, keywords in CATEGORY_KEYWORDS.items():
        if words.intersection(keywords):
            return category
    return "Business"


def summarize_article(content: str):
    text = " ".join(content.split())
    if not text:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    summary = " ".join(sentences[:2])
    return summary if len(summary) <= 300 else summary[:297].rstrip() + "..."


@celery.task(bind=True, max_retries=3)
def summarize_classify_and_article(self, article_id: int):
    """
    The worker creates its own database session. SQLAlchemy sessions and ORM
    objects must not be passed through Celery/Redis.

    1. classify article
    2. summarize article
    3. store values into db.
    """

    db = SessionLocal()

    try:
        article = db.query(Article).filter(Article.id == article_id).first()
        if article is None:
            return

        category_name = classify_article(db, article.title, article.content)
        category = db.query(Category).filter(Category.name.ilike(category_name)).first()
        if category is None:
            raise ValueError(f"Category does not exist: {category_name}")

        article.category = category
        article.summary = summarize_article(article.content)
        article.status = ArticleStatus.completed

        db.commit()
    except Exception:
        db.rollback()
        article = db.query(Article).filter(Article.id == article_id).first()
        if article is not None:
            article.status = ArticleStatus.failed
            db.commit()
        raise
    finally:
        db.close()

