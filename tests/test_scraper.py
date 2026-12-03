from utils.scrape_article import scrape_article


class FakeResponse:
    text = """
    <html>
        <head>
            <title>AI News</title>
            <meta property="og:site_name" content="Example News">
        </head>
        <body>
            <p>Artificial intelligence is changing software.</p>
            <p>Companies are using AI in new products.</p>
        </body>
    </html>
    """

    def raise_for_status(self):
        pass


class TestScraper:
    def test_scrape_article(self, monkeypatch):
        monkeypatch.setattr("utils.scrape_article.requests.get", lambda *args, **kwargs: FakeResponse())

        result = scrape_article("https://example.com/article")

        assert result["company_name"] == "Example News"
        assert result["title"] == "AI News"
        assert "Artificial intelligence" in result["content"]

    def test_scrape_endpoint_saves_article(self, client, monkeypatch):
        monkeypatch.setattr("routers.articles.scrape_article", lambda url: {
            "company_name": "Example News",
            "title": "Scraped article",
            "content": "Article content",
            "url": url,
        })

        response = client.post("/articles/scrape?url=https://example.com/scraped")

        assert response.status_code == 201
        assert response.json()["company_name"] == "Example News"
