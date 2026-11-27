from rest_framework.test import APITestCase

from .models import Game


class GameRatingFilterTests(APITestCase):
    def setUp(self):
        Game.objects.bulk_create(
            [
                Game(title="Alpha Quest", genre="action", rating="8.5"),
                Game(title="Alpha Runner", genre="action", rating="6.9"),
                Game(title="Alpha Tactics", genre="action", rating="9.6"),
                Game(title="Alpha Strategy", genre="strategy", rating="8.5"),
                Game(title="Beta Quest", genre="action", rating="8.5"),
            ]
        )

    def get_titles(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return {game["title"] for game in response.data["results"]}

    def test_rating_filters_combine_with_search_and_genre(self):
        self.assertEqual(
            self.get_titles(
                "/api/games/?search=Alpha&genre=action&min_rating=7&max_rating=9.5"
            ),
            {"Alpha Quest"},
        )

    def test_minimum_and_maximum_can_be_used_independently(self):
        self.assertEqual(
            self.get_titles("/api/games/?min_rating=9"),
            {"Alpha Tactics"},
        )
        self.assertEqual(
            self.get_titles("/api/games/?max_rating=7"),
            {"Alpha Runner"},
        )

    def test_invalid_rating_filters_return_field_errors(self):
        invalid_queries = [
            ("min_rating=not-a-number", "min_rating"),
            ("max_rating=not-a-number", "max_rating"),
            ("min_rating=-0.1", "min_rating"),
            ("max_rating=10.1", "max_rating"),
            ("min_rating=9&max_rating=8", "min_rating"),
            ("min_rating=NaN", "min_rating"),
        ]
        for query, error_field in invalid_queries:
            with self.subTest(query=query):
                response = self.client.get(f"/api/games/?{query}")
                self.assertEqual(response.status_code, 400)
                self.assertIn(error_field, response.data)