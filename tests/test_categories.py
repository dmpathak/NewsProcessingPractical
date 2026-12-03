class TestCategoryAPI:
    def test_create_category(self, client):
        response = client.post(
            "/categories",
            json={"name": "Technology", "keywords": "software, ai, computer"},
        )

        assert response.status_code == 201
        assert response.json()["name"] == "technology"
        assert response.json()["keywords"] == "software, ai, computer"

    def test_list_categories(self, client):
        client.post(
            "/categories",
            json={"name": "Finance", "keywords": "bank, loan, stock"},
        )

        response = client.get("/categories")

        assert response.status_code == 200
        assert response.json()[0]["name"] == "finance"

    def test_duplicate_category_returns_conflict(self, client):
        payload = {"name": "Sports", "keywords": "football, cricket"}
        client.post("/categories", json=payload)

        response = client.post("/categories", json=payload)

        assert response.status_code == 409
