from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0008_parkingsession_entry_time_nullable'),
    ]

    operations = [
        migrations.AddField(
            model_name='parkingsession',
            name='is_repeat',
            field=models.BooleanField(default=False, verbose_name='Повторный въезд'),
        ),
    ]
