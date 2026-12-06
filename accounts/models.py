from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    bio = models.TextField(blank=True)

    image = models.ImageField(
        upload_to='profile_pics',
        blank=True,
        null=True,
    )

    fav_game_1 = models.ForeignKey("games.Game", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    fav_game_2 = models.ForeignKey("games.Game", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    fav_game_3 = models.ForeignKey("games.Game", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    fav_game_4 = models.ForeignKey("games.Game", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")

    def favorite_games(self):
        return [g for g in (self.fav_game_1, self.fav_game_2, self.fav_game_3, self.fav_game_4) if g is not None]

    def __str__(self):
        return self.user.username

class Follow(models.Model):
    """One user following another. Two users who follow each other are friends."""

    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_links")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower_links")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["follower", "following"], name="follow_once"),
            models.CheckConstraint(condition=~models.Q(follower=models.F("following")), name="no_self_follow"),
        ]

    def __str__(self):
        return f"{self.follower} follows {self.following}"


class StoredFile(models.Model):
    """An uploaded file kept in the database, so profile pictures survive redeploys on Render."""

    name = models.CharField(max_length=255, unique=True)
    content = models.BinaryField()
    content_type = models.CharField(max_length=100, default="application/octet-stream")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ChatRoom(models.Model):
    name = models.CharField(max_length=100, blank=True)  # Blank for 1-on-1 DMs
    is_group = models.BooleanField(default=False)
    participants = models.ManyToManyField(User, related_name="chat_rooms")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.is_group:
            return self.name
        return "DM: " + ", ".join(u.username for u in self.participants.all())


class ChatMessage(models.Model):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"@{self.sender.username}: {self.body[:40]}"

class MessageReport(models.Model):
    REASON_CHOICES = [
        ("spam", "Spam"),
        ("rude", "Rude or abusive remarks"),
        ("harassment", "Harassment"),
        ("other", "Other"),
    ]

    message = models.ForeignKey(ChatMessage, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="message_reports")
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["message", "reporter"], name="one_report_per_user_per_message")
        ]

    def __str__(self):
        return f"{self.reporter} reported message #{self.message.id} ({self.reason})"

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    actor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_notifications")
    text = models.CharField(max_length=255)
    link = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"To {self.recipient}: {self.text}"

class Block(models.Model):
    blocker = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blocking_links")
    blocked = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blocked_by_links")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["blocker", "blocked"], name="unique_block")
        ]

    def __str__(self):
        return f"{self.blocker} blocked {self.blocked}"

    @staticmethod
    def hidden_user_ids(user):
        if not user or not user.is_authenticated:
            return []
        blocked_by_me = Block.objects.filter(blocker=user).values_list("blocked_id", flat=True)
        blocked_me = Block.objects.filter(blocked=user).values_list("blocker_id", flat=True)
        return list(set(blocked_by_me) | set(blocked_me))
