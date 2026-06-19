from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('activities/', views.activities, name='activities'),
    path('gallery/', views.gallery, name='gallery'),
    path('members/', views.members, name='members'),
    path('messages/', views.messages_view, name='messages'),
    path('send-message/', views.send_message, name='send_message'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # URLs pour le leader
    path('leader/', views.leader_dashboard, name='leader_dashboard'),
    path('leader/add-activity/', views.add_activity, name='add_activity'),
    path('leader/add-gallery-image/', views.add_gallery_image, name='add_gallery_image'),
    path('leader/delete-activity/<int:activity_id>/', views.delete_activity, name='delete_activity'),
    path('leader/delete-gallery-image/<int:image_id>/', views.delete_gallery_image, name='delete_gallery_image'),
    
    # URLs pour la messagerie améliorée
    path('api/users/', views.get_users_for_messaging, name='get_users_for_messaging'),
    path('api/conversation/<int:user_id>/', views.get_conversation, name='get_conversation'),
    
    # URLs pour l'agenda
    path('agenda/', views.agenda, name='agenda'),
    path('api/agenda/add/', views.add_agenda_event, name='add_agenda_event'),
    path('api/agenda/delete/<int:event_id>/', views.delete_agenda_event, name='delete_agenda_event'),
    
    # URLs pour les statistiques et notifications
    path('api/stats/', views.get_stats, name='get_stats'),
    path('api/notifications/count/', views.get_notifications_count, name='get_notifications_count'),
    path('api/unread-messages/', views.get_unread_messages_count, name='get_unread_messages'),
    path('api/unread-notifications/', views.get_unread_notifications, name='get_unread_notifications'),
]