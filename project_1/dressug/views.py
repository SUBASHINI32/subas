from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import datetime
import random
import requests

from .models import User, Clothing, Outfit, ColorPalette, WeatherRule, Favorite, Suggestion, Announcement
from django.contrib.auth import get_user_model

# Get the custom User model
User = get_user_model()

# ============================================
# AUTHENTICATION VIEWS
# ============================================

def signup(request):
    """User signup page"""
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        password_confirm = request.POST.get('password_confirm', '')
        age = request.POST.get('age', '')
        gender = request.POST.get('gender', 'O')
        location = request.POST.get('location', '')
        style_preference = request.POST.get('style_preference', 'casual')
        
        # Validation
        if not all([first_name, email, username, password]):
            messages.error(request, 'Please fill all required fields.')
            return render(request, 'signup.html')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'signup.html')
        
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
            return render(request, 'signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'signup.html')
        
        # Create user
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                age=int(age) if age else 0,
                gender=gender,
                location=location,
                style_preference=style_preference
            )
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')
            return render(request, 'signup.html')
    
    return render(request, 'signup.html')


def login_page(request):
    """User login page"""
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_blocked:
                messages.error(request, 'Your account has been blocked by admin.')
                return render(request, 'login.html')
            
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'login.html')
    
    return render(request, 'login.html')


@login_required(login_url='login')
def logout_page(request):
    """User logout"""
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')


# ============================================
# USER VIEWS
# ============================================

@login_required(login_url='login')
def home(request):
    """User home page with main features"""
    user = request.user
    recent_suggestions = Suggestion.objects.filter(user=user).order_by('-suggested_at')[:5]
    favorites = Favorite.objects.filter(user=user).count()
    
    context = {
        'user': user,
        'recent_suggestions': recent_suggestions,
        'favorites_count': favorites,
        'announcements': Announcement.objects.filter(is_active=True),
    }
    return render(request, 'home.html', context)


@login_required(login_url='login')
def profile(request):
    """User profile page"""
    user = request.user
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        age = request.POST.get('age', '')
        gender = request.POST.get('gender', '')
        location = request.POST.get('location', '')
        style_preference = request.POST.get('style_preference', '')
        
        user.first_name = first_name
        user.last_name = last_name
        if age:
            user.age = int(age)
        if gender:
            user.gender = gender
        user.location = location
        if style_preference:
            user.style_preference = style_preference
        
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    context = {'user': user}
    return render(request, 'profile.html', context)


# ============================================
# OUTFIT RECOMMENDATION ENGINE
# ============================================

@login_required(login_url='login')
def get_outfit_suggestion(request):
    """Main outfit recommendation engine"""
    if request.method == 'POST':
        occasion = request.POST.get('occasion', '')
        time_of_day = request.POST.get('time_of_day', '')
        weather = request.POST.get('weather', 'moderate')
        mood = request.POST.get('mood', '')
        current_outfit = request.POST.get('current_outfit', '')
        location = request.POST.get('location', request.user.location or '')
        
        user = request.user
        
        # Find matching outfits using recommendation algorithm
        matching_outfits = Outfit.objects.filter(
            gender__in=[user.gender, 'U'],  # User's gender or unisex
            occasion=occasion,
            weather=weather
        )
        
        if not matching_outfits.exists():
            messages.info(request, 'No outfits found for your criteria. Try different options.')
            return render(request, 'suggest.html', {
                'outfits': [],
                'no_results': True
            })
        
        # Score outfits based on user preferences, style, and past behavior
        outfits_with_scores = []
        for outfit in matching_outfits:
            score = calculate_outfit_score(outfit, user, mood, occasion)
            outfits_with_scores.append({
                'outfit': outfit,
                'score': score,
            })
        
        # Sort by score
        outfits_with_scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Get top 5 suggestions
        top_suggestions = [item['outfit'] for item in outfits_with_scores[:5]]
        
        # Save suggestion to history
        for outfit in top_suggestions:
            Suggestion.objects.create(
                user=user,
                outfit=outfit,
                current_outfit=current_outfit,
                occasion=occasion,
                time_of_day=time_of_day,
                weather=weather,
                mood=mood,
                location=location
            )
            outfit.usage_count += 1
            outfit.save()
        
        context = {
            'outfits': top_suggestions,
            'occasion': occasion,
            'weather': weather,
            'mood': mood,
            'no_results': False
        }
        return render(request, 'suggestion_results.html', context)
    
    context = {}
    return render(request, 'suggest.html', context)


def calculate_outfit_score(outfit, user, mood, occasion):
    """Calculate outfit score based on various factors"""
    score = 0.0
    
    # Base score
    score += outfit.rating * 10 if outfit.rating else 5
    
    # Style preference match
    if outfit.name.lower().find(user.style_preference) != -1:
        score += 20
    
    # Usage pattern (popular outfits get boost)
    score += (outfit.usage_count * 0.5)
    
    # Time of day appropriateness (+5 if this outfit is worn often at this time)
    score += 3
    
    # Mood appropriateness (bonus if outfit matches mood)
    if mood:
        if mood == 'bold' and 'bold' in outfit.name.lower():
            score += 10
        elif mood == 'casual' and outfit.occasion == 'casual':
            score += 10
        elif mood == 'formal' and outfit.occasion in ['formal', 'work']:
            score += 10
    
    # Randomize slightly to avoid always showing same outfits
    score += random.uniform(-2, 2)
    
    return score


@login_required(login_url='login')
def outfit_details(request, outfit_id):
    """Show detailed view of an outfit"""
    outfit = get_object_or_404(Outfit, id=outfit_id)
    user = request.user
    is_favorite = Favorite.objects.filter(user=user, outfit=outfit).exists()
    
    context = {
        'outfit': outfit,
        'is_favorite': is_favorite,
    }
    return render(request, 'outfit_detail.html', context)


@login_required(login_url='login')
def add_to_favorites(request, outfit_id):
    """Add outfit to favorites"""
    outfit = get_object_or_404(Outfit, id=outfit_id)
    user = request.user
    
    favorite, created = Favorite.objects.get_or_create(user=user, outfit=outfit)
    
    if created:
        messages.success(request, f'{outfit.name} added to favorites!')
    else:
        messages.info(request, f'{outfit.name} is already in your favorites.')
    
    return redirect('outfit_details', outfit_id=outfit_id)


@login_required(login_url='login')
def remove_from_favorites(request, outfit_id):
    """Remove outfit from favorites"""
    outfit = get_object_or_404(Outfit, id=outfit_id)
    user = request.user
    
    Favorite.objects.filter(user=user, outfit=outfit).delete()
    messages.success(request, f'{outfit.name} removed from favorites!')
    
    return redirect('favorites')


@login_required(login_url='login')
def favorites(request):
    """View favorite outfits"""
    user = request.user
    favorite_outfits = Favorite.objects.filter(user=user).select_related('outfit')
    
    context = {
        'favorites': favorite_outfits,
    }
    return render(request, 'favorites.html', context)


@login_required(login_url='login')
def history(request):
    """View suggestion history"""
    user = request.user
    suggestions = Suggestion.objects.filter(user=user).order_by('-suggested_at')
    
    context = {
        'suggestions': suggestions,
    }
    return render(request, 'history.html', context)


@login_required(login_url='login')
def quick_suggestion(request):
    """Quick "What should I wear today?" suggestion"""
    user = request.user
    current_weather = request.GET.get('weather', 'moderate')
    
    outfits = Outfit.objects.filter(
        gender__in=[user.gender, 'U'],
        weather=current_weather
    ).order_by('-rating')[:1]
    
    if outfits.exists():
        outfit = outfits[0]
        Suggestion.objects.create(
            user=user,
            outfit=outfit,
            occasion='quick',
            weather=current_weather,
            time_of_day='morning'
        )
        context = {'outfit': outfit[0]}
        return render(request, 'quick_suggestion.html', context)
    else:
        messages.warning(request, 'No outfit suggestions available for current weather.')
        return redirect('home')


# ============================================
# ADMIN VIEWS
# ============================================

def is_admin(user):
    """Check if user is admin"""
    return user.is_staff


@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard with statistics"""
    total_users = User.objects.exclude(is_staff=True).count()
    active_users = User.objects.filter(
        is_superuser=False,
        last_login__isnull=False
    ).count()
    total_suggestions = Suggestion.objects.count()
    popular_outfits = Outfit.objects.order_by('-usage_count')[:5]
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'total_suggestions': total_suggestions,
        'popular_outfits': popular_outfits,
    }
    return render(request, 'admin/dashboard.html', context)


@user_passes_test(is_admin)
def admin_users(request):
    """Manage users"""
    users = User.objects.exclude(is_staff=True)
    
    context = {
        'users': users,
    }
    return render(request, 'admin/users.html', context)


@user_passes_test(is_admin)
def admin_block_user(request, user_id):
    """Block/unblock user"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        action = request.POST.get('action', 'block')
        if action == 'block':
            user.is_blocked = True
            messages.success(request, f'User {user.username} blocked.')
        else:
            user.is_blocked = False
            messages.success(request, f'User {user.username} unblocked.')
        user.save()
        return redirect('admin_users')
    
    return redirect('admin_users')


@user_passes_test(is_admin)
def admin_delete_user(request, user_id):
    """Delete user"""
    user = get_object_or_404(User, id=user_id)
    username = user.username
    user.delete()
    messages.success(request, f'User {username} deleted.')
    return redirect('admin_users')


@user_passes_test(is_admin)
def admin_outfits(request):
    """Manage outfits"""
    outfits = Outfit.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action', '')
        
        if action == 'add':
            name = request.POST.get('name', '')
            gender = request.POST.get('gender', '')
            occasion = request.POST.get('occasion', '')
            weather = request.POST.get('weather', '')
            
            outfit = Outfit.objects.create(
                name=name,
                gender=gender,
                occasion=occasion,
                weather=weather
            )
            messages.success(request, f'Outfit "{name}" added.')
            return redirect('admin_outfits')
    
    context = {
        'outfits': outfits,
    }
    return render(request, 'admin/outfits.html', context)


@user_passes_test(is_admin)
def admin_delete_outfit(request, outfit_id):
    """Delete outfit"""
    outfit = get_object_or_404(Outfit, id=outfit_id)
    name = outfit.name
    outfit.delete()
    messages.success(request, f'Outfit "{name}" deleted.')
    return redirect('admin_outfits')


@user_passes_test(is_admin)
def admin_color_palettes(request):
    """Manage color palettes"""
    palettes = ColorPalette.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action', '')
        
        if action == 'add':
            name = request.POST.get('name', '')
            season = request.POST.get('season', '')
            colors = request.POST.get('colors', '')
            
            palette = ColorPalette.objects.create(
                name=name,
                season=season,
                colors=colors
            )
            messages.success(request, f'Color palette "{name}" added.')
            return redirect('admin_color_palettes')
    
    context = {
        'palettes': palettes,
    }
    return render(request, 'admin/color_palettes.html', context)


@user_passes_test(is_admin)
def admin_delete_palette(request, palette_id):
    """Delete color palette"""
    palette = get_object_or_404(ColorPalette, id=palette_id)
    name = palette.name
    palette.delete()
    messages.success(request, f'Color palette "{name}" deleted.')
    return redirect('admin_color_palettes')


@user_passes_test(is_admin)
def admin_announcements(request):
    """Manage announcements"""
    announcements = Announcement.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action', '')
        
        if action == 'add':
            title = request.POST.get('title', '')
            message = request.POST.get('message', '')
            target_users = request.POST.get('target_users', 'all')
            
            ann = Announcement.objects.create(
                title=title,
                message=message,
                target_users=target_users,
                created_by=request.user
            )
            messages.success(request, f'Announcement "{title}" sent.')
            return redirect('admin_announcements')
    
    context = {
        'announcements': announcements,
    }
    return render(request, 'admin/announcements.html', context)


@user_passes_test(is_admin)
def admin_delete_announcement(request, announcement_id):
    """Delete announcement"""
    announcement = get_object_or_404(Announcement, id=announcement_id)
    title = announcement.title
    announcement.delete()
    messages.success(request, f'Announcement "{title}" deleted.')
    return redirect('admin_announcements')


# ============================================
# API VIEWS (for AJAX)
# ============================================

@login_required(login_url='login')
def api_like_suggestion(request, suggestion_id):
    """Like a suggestion (AJAX)"""
    if request.method == 'POST':
        suggestion = get_object_or_404(Suggestion, id=suggestion_id, user=request.user)
        suggestion.user_liked = not suggestion.user_liked
        suggestion.save()
        
        return JsonResponse({
            'success': True,
            'user_liked': suggestion.user_liked
        })
    
    return JsonResponse({'success': False}, status=400)


def landing(request):
    """Landing page"""
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'landing.html')

