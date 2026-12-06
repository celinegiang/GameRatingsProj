from django.contrib import admin

from .models import Follow, Profile, StoredFile

admin.site.register(Profile)
admin.site.register(Follow)


@admin.register(StoredFile)
class StoredFileAdmin(admin.ModelAdmin):
    list_display = ["name", "content_type", "created_at"]
    exclude = ["content"]

from django.contrib import admin
from .models import ChatMessage, MessageReport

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
