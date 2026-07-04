#!/usr/bin/env python
"""
Test script for user group management
Run with: python test_group_management.py
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
django.setup()

from jarima.models import Polzovatel, JarimaMaydon
from django.contrib.auth.models import Group, User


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
                return True
        else:
            # Если у пользователя нет площадки, убираем из группы owner
            if user.groups.filter(name='owner').exists():
                user.groups.remove(owner_group)
                print(f'[OK] User {user.username} removed from owner group')
                return True
        
        print(f'No changes needed for {user.username}')
        return False
    except Exception as e:
        print(f'Error managing groups for user {user.username}: {str(e)}')
        return False


def main():
    print("=" * 60)
    print("USER GROUP MANAGEMENT TEST")
    print("=" * 60)
    
    # Get users and maydons
    users = User.objects.all()
    maydons = JarimaMaydon.objects.all()
    
    print(f"\nUsers: {users.count()}")
    for user in users:
        polzovatel = Polzovatel.objects.filter(user=user).first()
        has_maydon = polzovatel.jarimamaydon is not None if polzovatel else False
        is_in_owner = user.groups.filter(name='owner').exists()
        
        print(f"• {user.username}: has_maydon={has_maydon}, in_owner_group={is_in_owner}")
    
    print(f"\nMaydons: {maydons.count()}")
    for maydon in maydons:
        print(f"• {maydon.nomi} (ID: {maydon.id})")
    
    # Test 1: Assign user to maydon
    if users.exists() and maydons.exists():
        user = users.first()
        maydon = maydons.first()
        
        print(f"\n--- TEST 1: Assigning {user.username} to {maydon.nomi} ---")
        
        polzovatel = Polzovatel.objects.filter(user=user).first()
        if polzovatel:
            old_maydon = polzovatel.jarimamaydon
            polzovatel.jarimamaydon = maydon
            polzovatel.save()
            
            # Manage groups
            has_maydon = polzovatel.jarimamaydon is not None
            manage_user_groups(user, has_maydon)
            
            print(f"[OK] {user.username} assigned to {maydon.nomi}")
            
            # Check result
            is_in_owner = user.groups.filter(name='owner').exists()
            print(f"Result: in_owner_group = {is_in_owner}")
    
    # Test 2: Remove user from maydon
    if users.exists():
        user = users.first()
        
        print(f"\n--- TEST 2: Removing {user.username} from maydon ---")
        
        polzovatel = Polzovatel.objects.filter(user=user).first()
        if polzovatel:
            polzovatel.jarimamaydon = None
            polzovatel.save()
            
            # Manage groups
            has_maydon = polzovatel.jarimamaydon is not None
            manage_user_groups(user, has_maydon)
            
            print(f"[OK] {user.username} removed from maydon")
            
            # Check result
            is_in_owner = user.groups.filter(name='owner').exists()
            print(f"Result: in_owner_group = {is_in_owner}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main() 