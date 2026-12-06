from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Follow, Profile, StoredFile


class FollowAndProfileTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.celine = User.objects.create_user("celine", password="pass-Word-123")
        self.katia = User.objects.create_user("katia", password="pass-Word-123")
        self.client.force_login(self.celine)

    def follow(self, username):
        return self.client.post(reverse("toggle_follow", args=[username]))

    def test_public_profile(self):
        response = self.client.get(reverse("user_profile", args=["katia"]))
        self.assertContains(response, "@katia")
        self.assertContains(response, "Follow")

    def test_follow_unfollow_and_friends(self):
        self.follow("katia")
        self.assertTrue(Follow.objects.filter(follower=self.celine, following=self.katia).exists())
        Follow.objects.create(follower=self.katia, following=self.celine)
        response = self.client.get(reverse("user_profile", args=["katia"]))
        self.assertEqual(list(response.context["friends"]), [self.celine])
        self.assertContains(response, "Friends")
        self.follow("katia")
        self.assertFalse(Follow.objects.filter(follower=self.celine, following=self.katia).exists())

    def test_cannot_follow_yourself(self):
        self.follow("celine")
        self.assertFalse(Follow.objects.exists())

    def test_unknown_user_is_404(self):
        self.assertEqual(self.client.get(reverse("user_profile", args=["nobody"])).status_code, 404)


class ProfilePictureStorageTests(TestCase):
    def test_upload_is_saved_in_database_and_served(self):
        user = get_user_model().objects.create_user("celine", password="pass-Word-123")
        Profile.objects.create(user=user)
        self.client.force_login(user)

        buffer = BytesIO()
        Image.new("RGB", (1200, 900), "purple").save(buffer, format="JPEG")
        upload = SimpleUploadedFile("me.jpg", buffer.getvalue(), content_type="image/jpeg")
        self.client.post(reverse("profile"), {"username": "celine", "email": "", "bio": "hi", "image": upload})

        stored = StoredFile.objects.get()
        self.assertTrue(stored.name.startswith("profile_pics/"))
        self.assertLessEqual(max(Image.open(BytesIO(bytes(stored.content))).size), 512)

        response = self.client.get(user.profile.__class__.objects.get(user=user).image.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/jpeg")
