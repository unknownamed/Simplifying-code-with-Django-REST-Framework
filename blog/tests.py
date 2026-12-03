from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Post


class PostCreationTests(APITestCase):
    url = "/api/blog/posts/"

    def test_authenticated_user_becomes_author(self):
        author = get_user_model().objects.create_user(username="writer")
        self.client.force_authenticate(user=author)
        response = self.client.post(self.url, {"title": "First", "text": "Draft"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.get(pk=response.data["id"]).author, author)

    def test_guest_cannot_create_post(self):
        response = self.client.post(self.url, {"title": "First", "text": "Draft"}, format="json")
        self.assertIn(response.status_code, (401, 403))
        self.assertFalse(Post.objects.exists())

    def test_missing_title_is_rejected(self):
        self.client.force_authenticate(user=get_user_model().objects.create_user(username="writer"))
        response = self.client.post(self.url, {"text": "Draft"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("title", response.data)
