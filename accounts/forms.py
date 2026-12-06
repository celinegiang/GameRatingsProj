from django import forms
from django.contrib.auth.models import User
from .models import Profile

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "image", "fav_game_1", "fav_game_2", "fav_game_3", "fav_game_4"]
        labels = {
            "fav_game_1": "Favorite Game #1",
            "fav_game_2": "Favorite Game #2",
            "fav_game_3": "Favorite Game #3",
            "fav_game_4": "Favorite Game #4",
        }