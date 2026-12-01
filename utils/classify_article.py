import re

from sqlalchemy.orm import Session

from celery_worker import celery
from database import SessionLocal
from models import Category, Article, ArticleStatus

DEFAULT_CATEGORY = "other"


def classify_article(db: Session, title: str, content: str):
    """
    checking if title or content contains any above words or not. if has then give categories accordingly.
    :param title:
    :param content:
    :return:
    """
    words = set(re.findall(r"\b[a-z0-9]+\b", f"{title} {content}".casefold()))
    categories = db.query(Category).all()
    scores = {}
    for category in categories:
        keywords = {
            keyword.strip().casefold()
            for keyword in (category.keywords or "").split(",")
            if keyword.strip()
        }
        scores[category.name] = len(words.intersection(keywords))

    if not scores:
        return DEFAULT_CATEGORY

    best_category = max(scores, key=scores.get)
    return best_category if scores[best_category] else DEFAULT_CATEGORY


def summarize_article(content: str):
    """Create a deterministic short summary from the first two sentences."""
    text = " ".join(content.split())
    if not text:
        return ""
    sentences = re.findall(r".+?(?:[.!?](?=\s|$)|$)", text)
    summary = " ".join(sentence.strip() for sentence in sentences[:2])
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
            category = db.query(Category).filter(
                Category.name == "other"
            ).first()

        if category is None:
            category = Category(name="other")
            db.add(category)
            db.flush()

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

