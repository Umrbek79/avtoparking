from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('parking', '0010_parkingintegration_payment_type_receipt_uid'),
    ]

    operations = [
        migrations.RunSQL(
            sql="CREATE INDEX IF NOT EXISTS idx_blacklist_nomer ON parking_blacklist(nomer);",
            reverse_sql="DROP INDEX IF EXISTS idx_blacklist_nomer;",
        ),
        migrations.RunSQL(
            sql=(
                "CREATE INDEX IF NOT EXISTS idx_session_parking_status_exit "
                "ON parking_parkingsession(parking_id, status, exit_time DESC);"
            ),
            reverse_sql="DROP INDEX IF EXISTS idx_session_parking_status_exit;",
        ),
        migrations.RunSQL(
            sql=(
                "CREATE INDEX IF NOT EXISTS idx_session_parking_entry "
                "ON parking_parkingsession(parking_id, entry_time DESC);"
            ),
            reverse_sql="DROP INDEX IF EXISTS idx_session_parking_entry;",
        ),
    ]
