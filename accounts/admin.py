from django.contrib import admin

from .models import Follow, Profile, StoredFile

admin.site.register(Profile)
admin.site.register(Follow)


@admin.register(StoredFile)
class StoredFileAdmin(admin.ModelAdmin):
    list_display = ["name", "content_type", "created_at"]
    exclude = ["content"]
