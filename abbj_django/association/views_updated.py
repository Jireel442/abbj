from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import CustomUser, Announcement, Event, Activity, GalleryImage, Message, Notification
from .forms import CustomUserCreationForm
from django.db.models import Q
import json

def index(request):
    events = Event.objects.filter(public=True)[:3]
    stats = {
        'members': CustomUser.objects.count(),
        'events': Event.objects.count(),
        'views': 12000,  # placeholder
        'years': 9
    }
    return render(request, 'index.html', {'events': events, 'stats': stats})

def activities(request):
    activities = Activity.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'activities.html', {'videos': activities})

def gallery(request):
    photos = GalleryImage.objects.filter(is_active=True).order_by('-uploaded_at')
    return render(request, 'gallery.html', {'photos': photos})

@login_required
def members(request):
    if request.user.role == 'invite':
        messages.error(request, 'Accès limité pour invités')
        return redirect('index')
    announcements = Announcement.objects.all().order_by('-created_at')
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()
    unread_messages = Message.objects.filter(recipient=request.user, is_read=False).count()
    
    return render(request, 'members.html', {
        'announcements': announcements,
        'unread_notifications': unread_notifications,
        'unread_messages': unread_messages
    })

@login_required
def messages_view(request):
    if request.user.role == 'invite':
        messages.error(request, 'Accès limité pour invités')
        return redirect('index')
    
    # Récupérer les messages
    user_messages = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user)
    ).order_by('-created_at')
    
    # Marquer les messages comme lus
    Message.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    
    # Compter les notifications non lues
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()
    
    # Récupérer tous les utilisateurs pour le sélecteur
    all_users = CustomUser.objects.exclude(id=request.user.id)
    
    return render(request, 'messages.html', {
        'messages': user_messages,
        'all_users': all_users,
        'unread_notifications': unread_notifications
    })

@login_required
@require_POST
def send_message(request):
    recipient_id = request.POST.get('recipient_id')
    content = request.POST.get('content')
    
    if not recipient_id or not content:
        return JsonResponse({'error': 'Données invalides'}, status=400)
    
    recipient = get_object_or_404(CustomUser, id=recipient_id)
    
    message = Message.objects.create(
        sender=request.user,
        recipient=recipient,
        content=content
    )
    
    # Créer une notification pour le destinataire
    Notification.objects.create(
        user=recipient,
        notification_type='message',
        title=f'Nouveau message de {request.user.get_full_name()}',
        content=content,
        related_message=message
    )
    
    return JsonResponse({
        'success': True,
        'message': {
            'id': message.id,
            'sender': message.sender.get_full_name(),
            'content': message.content,
            'created_at': message.created_at.strftime('%H:%M'),
            'is_sender': True
        }
    })

@login_required
def notifications_view(request):
    if request.user.role == 'invite':
        return JsonResponse({'error': 'Accès limité'}, status=403)
    
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:10]
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    
    # Marquer comme lues
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return JsonResponse({
        'notifications': [
            {
                'id': notif.id,
                'type': notif.get_notification_type_display(),
                'title': notif.title,
                'content': notif.content[:50] + '...' if len(notif.content) > 50 else notif.content,
                'created_at': notif.created_at.strftime('%H:%M'),
                'is_read': notif.is_read
            }
            for notif in notifications
        ],
        'unread_count': unread_count
    })

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Inscription réussie ! Bienvenue sur KulturLink.')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Connexion réussie ! Bienvenue sur KulturLink.')
            return redirect('home')
        else:
            messages.error(request, 'Identifiants invalides. Veuillez vérifier votre nom d\'utilisateur et mot de passe.')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Vous êtes bien déconnecté.')
    return redirect('home')

# Vues pour le leader (rôle bureau)
@login_required
def leader_dashboard(request):
    if request.user.role != 'bureau':
        messages.error(request, 'Accès réservé au bureau')
        return redirect('index')
    
    activities = Activity.objects.all().order_by('-created_at')
    gallery_images = GalleryImage.objects.all().order_by('-uploaded_at')
    
    return render(request, 'leader_dashboard.html', {
        'activities': activities,
        'gallery_images': gallery_images
    })

@login_required
@require_POST
def add_activity(request):
    if request.user.role != 'bureau':
        return JsonResponse({'success': False, 'error': 'Accès refusé'})
    
    title = request.POST.get('title')
    description = request.POST.get('description')
    video_url = request.POST.get('video_url', '')
    
    if not title or not description:
        return JsonResponse({'success': False, 'error': 'Titre et description requis'})
    
    activity = Activity.objects.create(
        title=title,
        description=description,
        video_url=video_url if video_url else None,
        created_by=request.user
    )
    
    return JsonResponse({
        'success': True,
        'activity': {
            'id': activity.id,
            'title': activity.title,
            'description': activity.description,
            'video_url': activity.video_url,
            'created_at': activity.created_at.strftime('%d/%m/%Y %H:%M')
        }
    })

@login_required
@require_POST
def add_gallery_image(request):
    if request.user.role != 'bureau':
        return JsonResponse({'success': False, 'error': 'Accès refusé'})
    
    title = request.POST.get('title')
    description = request.POST.get('description', '')
    image = request.FILES.get('image')
    
    if not title or not image:
        return JsonResponse({'success': False, 'error': 'Titre et image requis'})
    
    gallery_image = GalleryImage.objects.create(
        title=title,
        description=description,
        image=image,
        uploaded_by=request.user
    )
    
    return JsonResponse({
        'success': True,
        'image': {
            'id': gallery_image.id,
            'title': gallery_image.title,
            'description': gallery_image.description,
            'image_url': gallery_image.image.url,
            'uploaded_at': gallery_image.uploaded_at.strftime('%d/%m/%Y %H:%M')
        }
    })

@login_required
@require_POST
def delete_activity(request, activity_id):
    if request.user.role != 'bureau':
        return JsonResponse({'success': False, 'error': 'Accès refusé'})
    
    try:
        activity = Activity.objects.get(id=activity_id)
        activity.delete()
        return JsonResponse({'success': True})
    except Activity.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Activité non trouvée'})

@login_required
@require_POST
def delete_gallery_image(request, image_id):
    if request.user.role != 'bureau':
        return JsonResponse({'success': False, 'error': 'Accès refusé'})
    
    try:
        image = GalleryImage.objects.get(id=image_id)
        image.delete()
        return JsonResponse({'success': True})
    except GalleryImage.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Image non trouvée'})

# Amélioration de la messagerie
@login_required
def send_message(request):
    if request.method == 'POST':
        recipient_id = request.POST.get('recipient_id')
        content = request.POST.get('content')
        
        if not recipient_id or not content:
            return JsonResponse({'success': False, 'error': 'Destinataire et contenu requis'})
        
        try:
            recipient = CustomUser.objects.get(id=recipient_id)
        except CustomUser.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Destinataire non trouvé'})
        
        message = Message.objects.create(
            sender=request.user,
            recipient=recipient,
            content=content
        )
        
        # Créer une notification
        Notification.objects.create(
            user=recipient,
            notification_type='message',
            title=f'Nouveau message de {request.user.get_full_name() or request.user.username}',
            content=content[:100] + '...' if len(content) > 100 else content,
            related_message=message
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'content': message.content,
                'created_at': message.created_at.strftime('%d/%m/%Y %H:%M'),
                'sender': request.user.get_full_name() or request.user.username
            }
        })
    
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'})

@login_required
def get_users_for_messaging(request):
    """Retourne la liste des utilisateurs pour la messagerie"""
    users = CustomUser.objects.exclude(id=request.user.id).values('id', 'username', 'first_name', 'last_name')
    user_list = []
    for user in users:
        user_list.append({
            'id': user['id'],
            'name': f"{user['first_name']} {user['last_name']}".strip() or user['username']
        })
    
    return JsonResponse({'users': user_list})

@login_required
def get_conversation(request, user_id):
    """Retourne la conversation avec un utilisateur spécifique"""
    other_user = get_object_or_404(CustomUser, id=user_id)
    
    # Récupérer tous les messages entre les deux utilisateurs
    messages = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=other_user)) |
        (Q(sender=other_user) & Q(recipient=request.user))
    ).order_by('created_at')
    
    # Marquer les messages reçus comme lus
    messages.filter(recipient=request.user, is_read=False).update(is_read=True)
    
    message_list = []
    for msg in messages:
        message_list.append({
            'id': msg.id,
            'content': msg.content,
            'created_at': msg.created_at.strftime('%d/%m/%Y %H:%M'),
            'is_sender': msg.sender == request.user,
            'sender_name': msg.sender.get_full_name() or msg.sender.username
        })
    
    return JsonResponse({
        'conversation': message_list,
        'other_user': {
            'id': other_user.id,
            'name': other_user.get_full_name() or other_user.username
        }
    })