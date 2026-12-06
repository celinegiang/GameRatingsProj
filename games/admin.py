from django.contrib import admin

# Register your models here.
from .models import Game, Genre, Platform, Rating, Review, ReviewReport

admin.site.register(Genre)
admin.site.register(Platform)
admin.site.register(Game)
admin.site.register(Rating)
admin.site.register(Review)
@admin.register(ReviewReport)
class ReviewReportAdmin(admin.ModelAdmin):
    list_display = ("review", "reason", "reporter", "created_at")
    list_filter = ("reason", "created_at")
    actions = ["delete_reported_reviews"]

    @admin.action(description="Delete selected reported reviews")
    def delete_reported_reviews(self, request, queryset):
        review_ids = queryset.values_list("review_id", flat=True)
        deleted_count, _ = Review.objects.filter(id__in=review_ids).delete()
        self.message_user(request, f"Removed {deleted_count} reported review(s).")