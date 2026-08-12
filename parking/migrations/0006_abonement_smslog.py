import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0005_userprofile'),
    ]

    operations = [
        migrations.CreateModel(
            name='Abonement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nomer', models.CharField(max_length=20, verbose_name='Номер авто')),
                ('telefon', models.CharField(max_length=20, verbose_name='Телефон')),
                ('tarif_type', models.CharField(
                    choices=[('1M', '1 Ойлик'), ('3M', '3 Ойлик'), ('6M', '6 Ойлик'), ('12M', 'Йиллик')],
                    max_length=5, verbose_name='Тариф'
                )),
                ('start_date', models.DateField(verbose_name='Дата начала')),
                ('end_date', models.DateField(blank=True, null=True, verbose_name='Дата конца')),
                ('summa', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, verbose_name='Сумма оплаты')),
                ('created', models.DateTimeField(auto_now_add=True)),
                ('parking', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='abonements',
                    to='parking.parking'
                )),
            ],
            options={
                'verbose_name': 'Абонемент',
                'verbose_name_plural': 'Абонементы',
                'ordering': ['-created'],
            },
        ),
        migrations.CreateModel(
            name='SmsLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('phone', models.CharField(max_length=20)),
                ('message', models.TextField()),
                ('sent_at', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(
                    choices=[('PENDING', 'Ожидает'), ('SENT', 'Отправлено'), ('FAILED', 'Ошибка')],
                    default='PENDING', max_length=10
                )),
                ('error_message', models.TextField(blank=True, null=True)),
                ('abonement', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='sms_logs',
                    to='parking.abonement'
                )),
            ],
            options={
                'verbose_name': 'SMS Лог',
                'verbose_name_plural': 'SMS Логи',
                'ordering': ['-sent_at'],
            },
        ),
    ]
