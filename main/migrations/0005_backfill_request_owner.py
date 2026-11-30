from django.db import migrations, models
from django.conf import settings
import django.db.models.deletion

def backfill(apps, schema_editor):
    User = apps.get_model("users", "User")
    Request = apps.get_model("main", "SupportRequest")
    alias = schema_editor.connection.alias
    owner = User.objects.using(alias).filter(is_superuser=True).first()
    if owner is None:
        owner = User.objects.using(alias).first()
    if owner is None:
        owner = User.objects.using(alias).create(username="legacy_owner", password="!")
    Request.objects.using(alias).filter(owner__isnull=True).update(owner_id=owner.pk)

class Migration(migrations.Migration):
    dependencies = [("main", "0004_supportrequest_owner_requestaccess")]
    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
        migrations.AlterField(model_name="supportrequest", name="owner",
            field=models.ForeignKey(to=settings.AUTH_USER_MODEL,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="support_requests", verbose_name="Владелец")),
    ]
