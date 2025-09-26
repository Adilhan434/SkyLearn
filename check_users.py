#!/usr/bin/env python

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import User
from django.contrib.auth.hashers import check_password

def check_users():
    print("=== Проверка пользователей ===")
    
    # Проверим всех преподавателей
    lecturers = User.objects.filter(is_lecturer=True)
    print(f"Найдено преподавателей: {lecturers.count()}")
    
    for lecturer in lecturers:
        print(f"Username: {lecturer.username}")
        print(f"ID: {lecturer.id}")
        print(f"Email: {lecturer.email}")
        print(f"Активен: {lecturer.is_active}")
        print(f"Пароль зашифрован: {lecturer.password[:50]}...")
        print("---")
    
    # Попробуем найти пользователя с логином lec-2025-3
    test_user = User.objects.filter(username='lec-2025-3').first()
    if test_user:
        print(f"\nНайден пользователь: {test_user.username}")
        print(f"ID: {test_user.id}")
        print(f"Преподаватель: {test_user.is_lecturer}")
        print(f"Активен: {test_user.is_active}")
        
        # Попробуем проверить пароль
        test_password = '0545432386469031319'
        password_valid = check_password(test_password, test_user.password)
        print(f"Пароль '{test_password}' правильный: {password_valid}")
        
        # Попробуем установить пароль заново
        print("\nУстанавливаем пароль заново...")
        test_user.set_password(test_password)
        test_user.save()
        
        # Проверим снова
        password_valid = check_password(test_password, test_user.password)
        print(f"После сброса пароль правильный: {password_valid}")
        
    else:
        print(f"\nПользователь с логином 'lec-2025-3' не найден!")
        
        # Создадим тестового преподавателя
        print("Создаем тестового преподавателя...")
        test_lecturer = User.objects.create_user(
            username='lec-2025-3',
            password='0545432386469031319',
            email='lecturer3@test.com',
            first_name='Test',
            last_name='Lecturer'
        )
        test_lecturer.is_lecturer = True
        test_lecturer.save()
        
        print(f"Создан пользователь: {test_lecturer.username}")
        print(f"Пароль: 0545432386469031319")

if __name__ == '__main__':
    check_users()
