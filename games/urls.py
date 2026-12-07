from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("games/", views.game_list, name="game_list"),
    path("games/<int:pk>/", views.game_detail, name="game_detail"),
    path("reviews/<int:pk>/react/", views.react_to_review, name="react_to_review"),
    path("reviews/<int:pk>/reply/", views.reply_to_review, name="reply_to_review"),
    path("reviews/<int:pk>/report/", views.report_review, name="report_review"),
    path("search/", views.search, name="search"),
    path("feed/", views.feed, name="feed"),
    path("reviews/<int:pk>/delete/", views.delete_review, name="delete_review"),
    path("replies/<int:pk>/delete/", views.delete_reply, name="delete_reply"),

]