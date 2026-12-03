ARTICLE = {
    "company_name": "The Forces that Shape our Universe: Gravity",
    "title": "New technology product",
    "url": "https://scienceandculture.com/2025/10/the-forces-that-shape-our-universe-gravity",
    "content": """
                    As a physicist, I’ve often thought that one of the most remarkable aspects of our universe is
                    the discovery that just four fundamental forces of nature govern natural interactions among 
                    all particles of matter. Most people have learned that these forces include gravity, 
                    electric and magnetic forces (combined into the electromagnetic force), and nuclear forces 
                    (separated into the so-called strong and weak forces). 
                    In a series of articles, I’ll highlight each of these forces and their unique roles in 
                    shaping the universe and in making life possible. A close look at these forces — individually
                    and in relation to each other — illuminates a level of design that is nothing short of 
                    amazing. And it’s certainly not necessary to know about the physics of forces to appreciate 
                    their effects!
                """
}


class TestArticleAPI:
    def test_create_article(self, client):
        """
        Test Create Article
        """
        response = client.post("/articles", json=ARTICLE)

        assert response.status_code == 201
        assert response.json()["status"] == "pending"
        assert response.json()["summary"] is None

    def test_duplicate_url_returns_conflict(self, client):
        """
        Test Create Article But Do not allow duplicate
        """
        client.post("/articles", json=ARTICLE)

        response = client.post("/articles", json=ARTICLE)

        assert response.status_code == 409

    def test_list_articles(self, client):
        """
        Test List all articles
        """
        
        client.post("/articles", json=ARTICLE)

        response = client.get("/articles")

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == ARTICLE["title"]
