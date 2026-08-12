from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0011_performance_indexes'),
    ]

    operations = [
        migrations.AddField(
            model_name='parkingsettings',
            name='receipt_device',
            field=models.CharField(
                blank=True,
                choices=[('POS', 'POS принтер'), ('KKM', 'Кассовый аппарат (ККМ)')],
                max_length=10,
                null=True,
                verbose_name='Устройство печати чека',
            ),
        ),
    ]
