#!/usr/bin/env python
import os
import django
import sys

# Configuration Django
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kulturlink.settings')
django.setup()

from association.models import CustomUser

# Créer des utilisateurs de test
users_data = [
    {
        'username': 'leader',
        'email': 'leader@example.com',
        'password': 'leader123',
        'role': 'bureau',
        'first_name': 'Marie',
        'last_name': 'Dubois'
    },
    {
        'username': 'member1',
        'email': 'member1@example.com',
        'password': 'member123',
        'role': 'membre',
        'first_name': 'Jean',
        'last_name': 'Martin'
    },
    {
        'username': 'member2',
        'email': 'member2@example.com',
        'password': 'member123',
        'role': 'membre',
        'first_name': 'Sophie',
        'last_name': 'Garcia'
    }
]

for user_data in users_data:
    try:
        user = CustomUser.objects.create_user(
            username=user_data['username'],
            email=user_data['email'],
            password=user_data['password'],
            role=user_data['role'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name']
        )
        print(f"Utilisateur créé: {user_data['username']} ({user_data['role']})")
    except Exception as e:
        print(f"Erreur pour {user_data['username']}: {e}")

print("\nComptes de test créés:")
print("Leader: leader/leader123 (rôle bureau)")
print("Membre1: member1/member123 (rôle membre)")
print("Membre2: member2/member123 (rôle membre)")