from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0007_parkingsettings_print_receipt'),
    ]

    operations = [
        migrations.AlterField(
            model_name='parkingsession',
            name='entry_time',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Время въезда'),
        ),
    ]
