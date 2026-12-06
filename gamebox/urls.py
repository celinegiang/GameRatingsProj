"""
URL configuration for gamebox project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path, re_path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path, re_path
from accounts import views as accounts_views
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/signup/", accounts_views.register, name="signup"),
    path("", include("games.urls")),
    path("", include('accounts.urls')),
    path("users/<str:username>/block/", accounts_views.toggle_block, name="toggle_block"),
]

# Serve uploaded profile pictures from the database (also on Render, where DEBUG is off).
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", accounts_views.media_file, name="media_file"),
]
