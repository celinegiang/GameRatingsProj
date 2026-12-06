from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Follow, Profile, StoredFile, Block, ChatMessage, ChatRoom, MessageReport, Notification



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


User = get_user_model()

class MessagingBlockNotificationTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="password123")
        self.bob = User.objects.create_user(username="bob", password="password123")
        self.charlie = User.objects.create_user(username="charlie", password="password123")

    def test_start_dm_and_send_message_creates_notification(self):
        self.client.login(username="alice", password="password123")
        resp = self.client.get(reverse("start_dm", args=["bob"]))
        room = ChatRoom.objects.get(is_group=False)
        self.assertRedirects(resp, reverse("chat_room", args=[room.id]))

        self.client.post(reverse("chat_room", args=[room.id]), {"body": "Hey Bob!"})
        self.assertEqual(ChatMessage.objects.filter(room=room).count(), 1)
        self.assertTrue(
            Notification.objects.filter(recipient=self.bob, actor=self.alice, is_read=False).exists()
        )

    def test_create_group_chat(self):
        self.client.login(username="alice", password="password123")
        resp = self.client.post(
            reverse("create_group"),
            {"name": "Co-op Squad", "members": [self.bob.id, self.charlie.id]},
        )
        room = ChatRoom.objects.get(name="Co-op Squad", is_group=True)
        self.assertRedirects(resp, reverse("chat_room", args=[room.id]))
        self.assertEqual(room.participants.count(), 3)

    def test_report_message(self):
        room = ChatRoom.objects.create(is_group=False)
        room.participants.add(self.alice, self.bob)
        msg = ChatMessage.objects.create(room=room, sender=self.bob, body="Spam link")

        self.client.login(username="alice", password="password123")
        self.client.post(reverse("report_message", args=[msg.id]), {"reason": "spam"})
        self.assertTrue(MessageReport.objects.filter(message=msg, reporter=self.alice).exists())

    def test_block_user_removes_follows_and_blocks_dm(self):
        Follow.objects.create(follower=self.alice, following=self.bob)
        Follow.objects.create(follower=self.bob, following=self.alice)

        self.client.login(username="alice", password="password123")
        self.client.post(reverse("toggle_block", args=["bob"]))

        self.assertTrue(Block.objects.filter(blocker=self.alice, blocked=self.bob).exists())
        self.assertFalse(Follow.objects.filter(follower=self.alice, following=self.bob).exists())
        self.assertFalse(Follow.objects.filter(follower=self.bob, following=self.alice).exists())

        # Attempting to DM a blocked user redirects away without creating a room
        self.client.get(reverse("start_dm", args=["bob"]))
        self.assertEqual(ChatRoom.objects.count(), 0)

    def test_notifications_page_marks_read(self):
        Notification.objects.create(
            recipient=self.alice,
            actor=self.bob,
            text="@bob started following you.",
            link="/users/bob/",
        )
        self.client.login(username="alice", password="password123")
        resp = self.client.get(reverse("notifications"))
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Notification.objects.filter(recipient=self.alice, is_read=False).exists())



class ReviewFixesTests(TestCase):
    """Checks for the fixes made while reviewing the messaging, report and block features."""

    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser("admin", "admin@example.com", "pass-Word-123")
        self.alice = User.objects.create_user("alice", password="pass-Word-123")
        self.bob = User.objects.create_user("bob", password="pass-Word-123")

    def test_admin_pages_for_reports_and_messages_load(self):
        from .models import ChatMessage, ChatRoom, MessageReport

        room = ChatRoom.objects.create()
        room.participants.add(self.alice, self.bob)
        message = ChatMessage.objects.create(room=room, sender=self.bob, body="hi")
        MessageReport.objects.create(message=message, reporter=self.alice, reason="spam")
        StoredFile.objects.create(name="profile_pics/a.jpg", content=b"x")
        self.client.force_login(self.admin)
        for url in [
            "/admin/accounts/messagereport/",
            "/admin/accounts/chatmessage/",
            "/admin/accounts/chatroom/",
            "/admin/accounts/storedfile/",
            "/admin/accounts/notification/",
            "/admin/games/reviewreport/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_admin_can_delete_reported_messages(self):
        from .models import ChatMessage, ChatRoom, MessageReport

        room = ChatRoom.objects.create()
        room.participants.add(self.alice, self.bob)
        message = ChatMessage.objects.create(room=room, sender=self.bob, body="spam spam")
        report = MessageReport.objects.create(message=message, reporter=self.alice, reason="spam")
        self.client.force_login(self.admin)
        self.client.post(
            "/admin/accounts/messagereport/",
            {"action": "delete_reported_messages", "_selected_action": [report.pk]},
        )
        self.assertFalse(ChatMessage.objects.filter(pk=message.pk).exists())

    def test_blocked_user_cannot_keep_messaging_in_old_dm(self):
        from .models import Block, ChatMessage

        self.client.force_login(self.alice)
        room_url = self.client.get(reverse("start_dm", args=["bob"]))["Location"]
        Block.objects.create(blocker=self.bob, blocked=self.alice)
        self.client.post(room_url, {"body": "are you there?"})
        self.assertFalse(ChatMessage.objects.exists())

    def test_group_needs_name_and_members(self):
        from .models import ChatRoom

        self.client.force_login(self.alice)
        self.client.post(reverse("create_group"), {"name": "", "members": [self.bob.pk]})
        self.assertFalse(ChatRoom.objects.exists())
        self.client.post(reverse("create_group"), {"name": "Co-op night", "members": [self.bob.pk]})
        self.assertEqual(set(ChatRoom.objects.get().participants.all()), {self.alice, self.bob})

    def test_pages_get_notification_count_and_hidden_users(self):
        from .models import Block

        Block.objects.create(blocker=self.alice, blocked=self.bob)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("home"))
        self.assertEqual(response.context["unread_count"], 0)
        self.assertEqual(response.context["hidden_user_ids"], [self.bob.pk])

    def test_windows_style_picture_names_use_forward_slashes(self):
        from .storage import DatabaseStorage
        from django.core.files.base import ContentFile

        storage = DatabaseStorage()
        name = storage.save("profile_pics\\me.png", ContentFile(b"not really an image"))
        self.assertEqual(name, "profile_pics/me.png")
        self.assertEqual(storage.url("profile_pics\\me.png"), "/media/profile_pics/me.png")
