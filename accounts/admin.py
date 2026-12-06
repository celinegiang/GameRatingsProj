from django.contrib import admin

from .models import Block, ChatMessage, ChatRoom, Follow, MessageReport, Notification, Profile, StoredFile

admin.site.register(Profile)
admin.site.register(Follow)
admin.site.register(Block)


@admin.register(StoredFile)
class StoredFileAdmin(admin.ModelAdmin):
    list_display = ["name", "content_type", "created_at"]
    exclude = ["content"]


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ["__str__", "is_group", "updated_at"]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ["sender", "room", "body", "created_at"]
    search_fields = ["body", "sender__username"]


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["recipient", "text", "is_read", "created_at"]


@admin.register(MessageReport)
class MessageReportAdmin(admin.ModelAdmin):
    list_display = ("message", "reason", "reporter", "created_at")
    list_filter = ("reason", "created_at")
    actions = ["delete_reported_messages"]

    @admin.action(description="Delete selected reported messages")
    def delete_reported_messages(self, request, queryset):
        msg_ids = queryset.values_list("message_id", flat=True)
        deleted_count, _ = ChatMessage.objects.filter(id__in=msg_ids).delete()
        self.message_user(request, f"Removed {deleted_count} reported message(s).")
