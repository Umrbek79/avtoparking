#!/usr/bin/env python
"""
Тестовый скрипт для проверки логики выезда автомобилей
"""
import os
import sys
import django
from datetime import datetime, timedelta

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jarima_maydon.settings')
django.setup()

from jarima.models import *
from django.contrib.auth.models import User
from django.utils import timezone


def test_exit_logic():
    """Тестирование логики выезда автомобилей"""
    print("=== Тестирование логики выезда автомобилей ===\n")
    
    # Создаем тестового пользователя и штрафплощадку
    user, created = User.objects.get_or_create(
        username='test_owner',
        defaults={'email': 'test@example.com'}
    )
    
    viloyat, created = Viloyat.objects.get_or_create(viloyat='Тестовый вилоят')
    tumanshahar, created = Tumanshahar.objects.get_or_create(
        tumanshahar='Тестовый туман',
        viloyat=viloyat
    )
    
    maydon, created = JarimaMaydon.objects.get_or_create(
        user=user,
        defaults={
            'nomi': 'Тестовая штрафплощадка',
            'viloyat': viloyat,
            'tumanshahar': tumanshahar,
            'adres': 'Тестовый адрес',
            'telefon': '123456789'
        }
    )
    
    # Создаем тариф
    tarif, created = Tarif.objects.get_or_create(
        jarimamaydon=maydon,
        tarif_type='Дневной',
        defaults={'tarif': 50000.0}
    )
    
    # Создаем тип и модель автомобиля
    tip, created = TipAvto.objects.get_or_create(tip='Легковой')
    model, created = ModelAvto.objects.get_or_create(modelavto='Nexia')
    
    # Создаем автомобиль (5 дней назад)
    avto = Avto.objects.create(
        jarimamaydon=maydon,
        nomer='01A777BB',
        tip=tip,
        modelavto=model,
        sana=timezone.now() - timedelta(days=5),
        xaydovchi_fio='Иванов И.И.',
        olib_keldi='Петров П.П.'
    )
    
    print(f"Создан автомобиль: {avto.nomer}")
    print(f"Дата поступления: {avto.sana}")
    print(f"Тариф: {tarif.tarif} сум/день")
    
    # Рассчитываем общую сумму
    days = (timezone.now().date() - avto.sana.date()).days + 1
    total_summa = days * float(tarif.tarif)
    print(f"Количество дней: {days}")
    print(f"Общая сумма: {total_summa} сум")
    
    # Симулируем частичную оплату
    oplata1 = Oplata.objects.create(
        jarimamaydon=maydon,
        avto=avto,
        summa=150000.0,
        primech='Частичная оплата'
    )
    
    oplata2 = Oplata.objects.create(
        jarimamaydon=maydon,
        avto=avto,
        summa=100000.0,
        primech='Доплата'
    )
    
    total_oplata = Oplata.objects.filter(avto=avto).aggregate(
        total=models.Sum('summa')
    )['total'] or 0
    
    ostatok = total_summa - total_oplata
    
    print(f"\nОплачено: {total_oplata} сум")
    print(f"Остаток: {ostatok} сум")
    
    if ostatok > 0:
        print("[ERROR] Автомобиль НЕ готов к выезду (неполная оплата)")
        
        # Доплачиваем остаток
        oplata3 = Oplata.objects.create(
            jarimamaydon=maydon,
            avto=avto,
            summa=ostatok,
            primech='Финальная оплата'
        )
        
        total_oplata = Oplata.objects.filter(avto=avto).aggregate(
            total=models.Sum('summa')
        )['total'] or 0
        
        ostatok = total_summa - total_oplata
        print(f"\nПосле доплаты:")
        print(f"Оплачено: {total_oplata} сум")
        print(f"Остаток: {ostatok} сум")
    
    if ostatok <= 0:
        print("[OK] Автомобиль готов к выезду (полная оплата)")
        
        # Создаем разрешение и запись о выезде
        ruxsat = Ruxsat.objects.create(
            jarimamaydon=maydon,
            avto=avto,
            ruxsat_fio='Сидоров С.С.',
            primech='Полная оплата произведена'
        )
        
        chiqish = AvtoChiqish.objects.create(
            avto=avto,
            primech='Автомобиль выехал'
        )
        
        print(f"\n[OK] Выезд зарегистрирован:")
        print(f"   Разрешение выдал: {ruxsat.ruxsat_fio}")
        print(f"   Время выезда: {chiqish.chiqish}")
        
        # Показываем историю оплат
        print(f"\nИстория оплат:")
        oplatas = Oplata.objects.filter(avto=avto).order_by('sana')
        for i, oplata in enumerate(oplatas, 1):
            print(f"   {i}. {oplata.sana.strftime('%d.%m.%Y %H:%M')} - {oplata.summa} сум ({oplata.primech})")
    
    print("\n=== Тест завершен ===")


if __name__ == '__main__':
    test_exit_logic() 