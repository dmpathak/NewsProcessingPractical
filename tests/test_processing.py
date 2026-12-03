from models import Category
from utils.classify_article import classify_article, summarize_article


class TestArticleProcessing:
    def test_classify_article_using_database_keywords(self, db_session):        
        # 1. add category to database
        db_session.add(Category(name="technology", keywords="software, ai, computer"))
        db_session.commit()

        # 2. classify article based on title and content
        result = classify_article(
            db_session,
            "New AI software", # title
            "The computer company released a product.", # content
        )

        # got classified into "technology" because tile + content has its keywords
        assert result == "technology"


    def test_unknown_article_uses_other(self, db_session):
        # 1. add category to database
        db_session.add(Category(name="technology", keywords="software, ai"))
        db_session.commit()

        # 2. classify article based on title and content
        result = classify_article(db_session, "Weather report", "It will rain today.")

        # got classified into "other" because no keywords match
        assert result == "other"


    def test_summarize_article(self):
        result = summarize_article("First sentence. Second sentence. Third sentence.")
        assert result == "First sentence. Second sentence."


    def test_process_endpoint_starts_background_task(self, client, monkeypatch):
        """ Whole Processing functionality """
        article = client.post(
            "/articles",
            json={
                "company_name": "Example News",
                "title": "A title",
                "url": "https://example.com/process",
                "content": "Some content.",
            },
        ).json()

        class FakeTask:
            id = "test-job-id"

        monkeypatch.setattr(
            "routers.articles.summarize_classify_and_article.delay",
            lambda article_id: FakeTask(),
        )

        response = client.post(f"/articles/{article['id']}/process")

        assert response.status_code == 200
        assert response.json()["job_id"] == "test-job-id"
