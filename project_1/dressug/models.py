from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import hashlib

# User model using Django's AbstractUser for authentication
class User(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    STYLE_CHOICES = [
        ('casual', 'Casual'),
        ('formal', 'Formal'),
        ('sporty', 'Sporty'),
        ('traditional', 'Traditional'),
    ]
    
    # AbstractUser already includes: username, email, password, first_name, last_name
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='O')
    location = models.CharField(max_length=100, blank=True)
    style_preference = models.CharField(max_length=20, choices=STYLE_CHOICES, default='casual')
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    is_blocked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"


# Clothing items (tops, bottoms, footwear)
class Clothing(models.Model):
    CLOTHING_TYPE = [
        ('top', 'Top'),
        ('bottom', 'Bottom'),
        ('footwear', 'Footwear'),
        ('accessory', 'Accessory'),
    ]
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('U', 'Unisex'),
    ]
    
    WEATHER_CHOICES = [
        ('hot', 'Hot'),
        ('cold', 'Cold'),
        ('rainy', 'Rainy'),
        ('moderate', 'Moderate'),
    ]
    
    name = models.CharField(max_length=100)
    clothing_type = models.CharField(max_length=20, choices=CLOTHING_TYPE)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='U')
    color = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    weather_suitable = models.CharField(max_length=20, choices=WEATHER_CHOICES)
    occasions = models.CharField(max_length=200)  # comma-separated occasions
    image = models.ImageField(upload_to='clothing/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.clothing_type})"


# Complete outfit combinations
class Outfit(models.Model):
    OCCASION_CHOICES = [
        ('casual', 'Casual'),
        ('work', 'Work'),
        ('party', 'Party'),
        ('festival', 'Festival'),
        ('sports', 'Sports'),
        ('traditional', 'Traditional'),
    ]
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('U', 'Unisex'),
    ]
    
    WEATHER_CHOICES = [
        ('hot', 'Hot'),
        ('cold', 'Cold'),
        ('rainy', 'Rainy'),
        ('moderate', 'Moderate'),
    ]
    
    name = models.CharField(max_length=150)
    top = models.ForeignKey(Clothing, on_delete=models.SET_NULL, null=True, related_name='outfits_as_top')
    bottom = models.ForeignKey(Clothing, on_delete=models.SET_NULL, null=True, related_name='outfits_as_bottom')
    footwear = models.ForeignKey(Clothing, on_delete=models.SET_NULL, null=True, related_name='outfits_as_footwear')
    accessories = models.CharField(max_length=200, blank=True)  # comma-separated accessories
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    occasion = models.CharField(max_length=20, choices=OCCASION_CHOICES)
    weather = models.CharField(max_length=20, choices=WEATHER_CHOICES)
    description = models.TextField(blank=True)
    rating = models.FloatField(default=0.0)
    image = models.ImageField(upload_to='outfits/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    usage_count = models.IntegerField(default=0)
    
    def __str__(self):
        return self.name


# Color combinations for style advice
class ColorPalette(models.Model):
    SEASON_CHOICES = [
        ('spring', 'Spring'),
        ('summer', 'Summer'),
        ('autumn', 'Autumn'),
        ('winter', 'Winter'),
    ]
    
    name = models.CharField(max_length=100)
    colors = models.TextField()  # comma-separated hex codes
    season = models.CharField(max_length=20, choices=SEASON_CHOICES)
    description = models.TextField(blank=True)
    is_trending = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.season}"


# Weather-based outfit rules
class WeatherRule(models.Model):
    WEATHER_CHOICES = [
        ('hot', 'Hot'),
        ('cold', 'Cold'),
        ('rainy', 'Rainy'),
        ('moderate', 'Moderate'),
    ]
    
    weather_type = models.CharField(max_length=20, choices=WEATHER_CHOICES, unique=True)
    recommended_colors = models.TextField()  # comma-separated colors
    recommended_fabric = models.TextField()  # cotton, wool, waterproof, etc.
    recommended_clothing_types = models.TextField()  # comma-separated
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"Rules for {self.weather_type} weather"


# User's favorite outfits
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'outfit']
    
    def __str__(self):
        return f"{self.user.username} - {self.outfit.name}"


# Suggestion history
class Suggestion(models.Model):
    MOOD_CHOICES = [
        ('happy', 'Happy'),
        ('confident', 'Confident'),
        ('relaxed', 'Relaxed'),
        ('bold', 'Bold'),
    ]
    
    TIME_CHOICES = [
        ('morning', 'Morning'),
        ('afternoon', 'Afternoon'),
        ('evening', 'Evening'),
        ('night', 'Night'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suggestions')
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE)
    current_outfit = models.CharField(max_length=200, blank=True)  # what user is wearing now
    occasion = models.CharField(max_length=50)
    time_of_day = models.CharField(max_length=20, choices=TIME_CHOICES)
    weather = models.CharField(max_length=50)
    mood = models.CharField(max_length=20, choices=MOOD_CHOICES)
    location = models.CharField(max_length=100, blank=True)
    suggested_at = models.DateTimeField(auto_now_add=True)
    user_liked = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Suggestion for {self.user.username} - {self.suggested_at}"


# Admin announcements
class Announcement(models.Model):
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    target_users = models.CharField(max_length=20, choices=[
        ('all', 'All Users'),
        ('male', 'Male Users'),
        ('female', 'Female Users'),
        ('other', 'Other'),
    ], default='all')
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title
