# Generated manually — makemigrations hangs in this environment (celery import stall, unrelated to this change)

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0015_parkingsession_parking_par_parking_47d509_idx_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='paidparkingtarif',
            name='from_minutes',
            field=models.BigIntegerField(verbose_name='От (минут)'),
        ),
        migrations.AlterField(
            model_name='paidparkingtarif',
            name='to_minutes',
            field=models.BigIntegerField(verbose_name='До (минут)'),
        ),
    ]
