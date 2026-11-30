from django.db import migrations

def seed(apps, schema_editor):
    model = apps.get_model('main', 'SupportCategory')
    for slug, name in [('device','Неисправность устройства'),('access','Проблема с доступом'),('other','Другое')]:
        model.objects.using(schema_editor.connection.alias).get_or_create(slug=slug, defaults={'name':name})

class Migration(migrations.Migration):
    dependencies = [('main', '0002_supportcategory_supportrequest')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
