from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0006_abonement_smslog'),
    ]

    operations = [
        migrations.AddField(
            model_name='parkingsettings',
            name='print_receipt',
            field=models.BooleanField(default=False, verbose_name='Печатать чек'),
        ),
    ]
