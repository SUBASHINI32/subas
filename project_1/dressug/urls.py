from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # Landing and Auth
    path('', views.landing, name='landing'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
    
    # User Views
    path('home/', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    
    # Outfit Recommendation
    path('suggest/', views.get_outfit_suggestion, name='suggest'),
    path('suggestion-results/', views.get_outfit_suggestion, name='suggestion_results'),
    path('outfit/<int:outfit_id>/', views.outfit_details, name='outfit_details'),
    path('outfit/<int:outfit_id>/add-favorite/', views.add_to_favorites, name='add_favorite'),
    path('outfit/<int:outfit_id>/remove-favorite/', views.remove_from_favorites, name='remove_favorite'),
    path('favorites/', views.favorites, name='favorites'),
    path('history/', views.history, name='history'),
    path('quick-suggestion/', views.quick_suggestion, name='quick_suggestion'),
    
    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-users/<int:user_id>/block/', views.admin_block_user, name='admin_block_user'),
    path('admin-users/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),
    path('admin-outfits/', views.admin_outfits, name='admin_outfits'),
    path('admin-outfits/<int:outfit_id>/delete/', views.admin_delete_outfit, name='admin_delete_outfit'),
    path('admin-color-palettes/', views.admin_color_palettes, name='admin_color_palettes'),
    path('admin-color-palettes/<int:palette_id>/delete/', views.admin_delete_palette, name='admin_delete_palette'),
    path('admin-announcements/', views.admin_announcements, name='admin_announcements'),
    path('admin-announcements/<int:announcement_id>/delete/', views.admin_delete_announcement, name='admin_delete_announcement'),
    
    # API
    path('api/suggestion/<int:suggestion_id>/like/', views.api_like_suggestion, name='api_like_suggestion'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
