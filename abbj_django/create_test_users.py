#!/usr/bin/env python
import os
import django
import sys

# Configuration Django
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kulturlink.settings')
django.setup()

from association.models import CustomUser

# Ajouter des utilisateurs de test pour vérifier les limites
test_users = [
    # Bureau - jusqu'à 6
    {'username': 'bureau1', 'email': 'bureau1@example.com', 'password': 'test123', 'role': 'bureau', 'first_name': 'Bureau', 'last_name': 'Un'},
    {'username': 'bureau2', 'email': 'bureau2@example.com', 'password': 'test123', 'role': 'bureau', 'first_name': 'Bureau', 'last_name': 'Deux'},
    {'username': 'bureau3', 'email': 'bureau3@example.com', 'password': 'test123', 'role': 'bureau', 'first_name': 'Bureau', 'last_name': 'Trois'},
    {'username': 'bureau4', 'email': 'bureau4@example.com', 'password': 'test123', 'role': 'bureau', 'first_name': 'Bureau', 'last_name': 'Quatre'},
    {'username': 'bureau5', 'email': 'bureau5@example.com', 'password': 'test123', 'role': 'bureau', 'first_name': 'Bureau', 'last_name': 'Cinq'},
    
    # MC - seulement 1
    {'username': 'mc_user', 'email': 'mc@example.com', 'password': 'test123', 'role': 'mc', 'first_name': 'MC', 'last_name': 'Unique'},
    
    # Membres réguliers
    {'username': 'member3', 'email': 'member3@example.com', 'password': 'test123', 'role': 'membre', 'first_name': 'Membre', 'last_name': 'Trois'},
    {'username': 'member4', 'email': 'member4@example.com', 'password': 'test123', 'role': 'membre', 'first_name': 'Membre', 'last_name': 'Quatre'},
    
    # Invité - pas de code
    {'username': 'guest1', 'email': 'guest@example.com', 'password': 'test123', 'role': 'invite', 'first_name': 'Guest', 'last_name': 'User'},
]

for user_data in test_users:
    try:
        user = CustomUser.objects.create_user(
            username=user_data['username'],
            email=user_data['email'],
            password=user_data['password'],
            role=user_data['role'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name']
        )
        print(f"✓ Créé: {user_data['username']} ({user_data['role']})")
    except Exception as e:
        print(f"✗ Erreur pour {user_data['username']}: {e}")

print("\n=== Résumé des utilisateurs ===")
print(f"Bureau: {CustomUser.objects.filter(role='bureau').count()}/6")
print(f"MC: {CustomUser.objects.filter(role='mc').count()}/1")
print(f"Membres: {CustomUser.objects.filter(role='membre').count()} (illimité)")
print(f"Invités: {CustomUser.objects.filter(role='invite').count()}")
print(f"Total: {CustomUser.objects.count()}")

print("\n=== Codes d'accès ===")
print("Bureau: abbj2027 (max 6 personnes)")
print("MC: mc2027 (unique)")
print("Membre: mbr2027 (illimité)")
print("Invité: aucun code")