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