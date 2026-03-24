from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Clothing, Outfit, ColorPalette, WeatherRule, Favorite, Suggestion, Announcement

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin"""
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('age', 'gender', 'location', 'style_preference', 'profile_picture', 'is_blocked')}),
    )
    list_display = ('username', 'email', 'get_full_name', 'gender', 'age', 'is_blocked', 'is_staff')
    list_filter = ('gender', 'style_preference', 'is_blocked', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'


@admin.register(Clothing)
class ClothingAdmin(admin.ModelAdmin):
    """Clothing Admin"""
    list_display = ('name', 'clothing_type', 'gender', 'color', 'weather_suitable')
    list_filter = ('clothing_type', 'gender', 'weather_suitable')
    search_fields = ('name', 'color', 'description')
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'clothing_type', 'gender', 'color')}),
        ('Details', {'fields': ('description', 'weather_suitable', 'occasions', 'image')}),
    )


@admin.register(Outfit)
class OutfitAdmin(admin.ModelAdmin):
    """Outfit Admin"""
    list_display = ('name', 'gender', 'occasion', 'weather', 'rating', 'usage_count')
    list_filter = ('gender', 'occasion', 'weather')
    search_fields = ('name', 'description', 'accessories')
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'description', 'gender', 'occasion', 'weather')}),
        ('Components', {'fields': ('top', 'bottom', 'footwear', 'accessories')}),
        ('Details', {'fields': ('image', 'rating', 'usage_count')}),
    )


@admin.register(ColorPalette)
class ColorPaletteAdmin(admin.ModelAdmin):
    """Color Palette Admin"""
    list_display = ('name', 'season', 'is_trending', 'created_at')
    list_filter = ('season', 'is_trending')
    search_fields = ('name', 'description')


@admin.register(WeatherRule)
class WeatherRuleAdmin(admin.ModelAdmin):
    """Weather Rule Admin"""
    list_display = ('weather_type', 'recommended_fabric')
    fieldsets = (
        ('Weather Type', {'fields': ('weather_type',)}),
        ('Recommendations', {'fields': ('recommended_colors', 'recommended_fabric', 'recommended_clothing_types')}),
        ('Description', {'fields': ('description',)}),
    )


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Favorite Outfits Admin"""
    list_display = ('user', 'outfit', 'saved_at')
    list_filter = ('saved_at', 'user')
    search_fields = ('user__username', 'outfit__name')
    readonly_fields = ('saved_at',)


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    """Suggestion History Admin"""
    list_display = ('user', 'outfit', 'occasion', 'mood', 'suggested_at', 'user_liked')
    list_filter = ('suggested_at', 'occasion', 'weather', 'mood', 'user_liked')
    search_fields = ('user__username', 'outfit__name', 'location')
    readonly_fields = ('suggested_at',)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    """Admin Announcements"""
    list_display = ('title', 'created_by', 'target_users', 'is_active', 'created_at')
    list_filter = ('is_active', 'target_users', 'created_at')
    search_fields = ('title', 'message')
    readonly_fields = ('created_at',)
