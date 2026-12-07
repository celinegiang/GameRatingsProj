from django.urls import path
from . import views

urlpatterns = [
path('register/', views.register, name='signup'),
path('profile/', views.profile, name='profile'),
path('users/<str:username>/', views.user_profile, name='user_profile'),
path('users/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
path("messages/", views.inbox, name="inbox"),
path("messages/dm/<str:username>/", views.start_dm, name="start_dm"),
path("messages/room/<int:room_id>/", views.chat_room, name="chat_room"),
path("messages/new-group/", views.create_group, name="create_group"),
path("messages/report/<int:message_id>/", views.report_message, name="report_message"),
path("notifications/", views.notifications_list, name="notifications"),
path("notifications/<int:notif_id>/read/", views.read_notification, name="read_notification"),
path("notifications/read-all/", views.mark_all_notifications_read, name="mark_all_notifications_read"),
path("messages/room/<int:room_id>/leave/", views.leave_group, name="leave_group"),
path("messages/message/<int:msg_id>/delete/", views.delete_message, name="delete_message"),

]