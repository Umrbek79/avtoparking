#!/usr/bin/env python
"""
Simple script to assign users to JarimaMaydon
Run with: python assign_users.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
django.setup()

from jarima.models import Polzovatel, JarimaMaydon
from django.contrib.auth.models import Group


def manage_user_groups(user, has_maydon):
    """
    Управляет группами пользователя в зависимости от наличия штрафной площадки
    """
    try:
        owner_group, created = Group.objects.get_or_create(name='owner')
        
        if has_maydon:
            # Если у пользователя есть площадка, добавляем в группу owner
            if not user.groups.filter(name='owner').exists():
                user.groups.add(owner_group)
                print(f'[OK] User {user.username} added to owner group')
        else:
            # Если у пользователя нет площадки, убираем из группы owner
            if user.groups.filter(name='owner').exists():
                user.groups.remove(owner_group)
                print(f'[OK] User {user.username} removed from owner group')
    except Exception as e:
        print(f'Error managing groups for user {user.username}: {str(e)}')

def main():
    print("=" * 60)
    print("USER ASSIGNMENT SCRIPT")
    print("=" * 60)
    
    # Show available maydons
    maydons = JarimaMaydon.objects.all()
    print("\nAvailable JarimaMaydon:")
    print("-" * 40)
    for maydon in maydons:
        print(f"ID: {maydon.id} - {maydon.nomi}")
    
    # Show users without maydon
    users_without_maydon = Polzovatel.objects.filter(jarimamaydon__isnull=True)
    print(f"\nUsers without maydon: {users_without_maydon.count()}")
    print("-" * 40)
    for polzovatel in users_without_maydon:
        print(f"• {polzovatel.user.username} ({polzovatel.user.email})")
    
    if users_without_maydon.count() == 0:
        print("\n[OK] All users are already assigned to maydons!")
        return
    
    # Assign users to first maydon
    if maydons.exists():
        first_maydon = maydons.first()
        print(f"\nAssigning all users to: {first_maydon.nomi} (ID: {first_maydon.id})")
        
        updated_count = 0
        for polzovatel in users_without_maydon:
            polzovatel.jarimamaydon = first_maydon
            polzovatel.save()
            
            # Управляем группами пользователя
            has_maydon = polzovatel.jarimamaydon is not None
            manage_user_groups(polzovatel.user, has_maydon)
            
            print(f"[OK] Assigned {polzovatel.user.username} to {first_maydon.nomi}")
            updated_count += 1
        
        print(f"\n[OK] Successfully assigned {updated_count} users!")
    else:
        print("\n[ERROR] No maydons available!")

if __name__ == "__main__":
    main() 