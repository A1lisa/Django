from django.db import migrations


STATUS_MAP = {
    "NEW": "Новый",
    "ASSEMBLING": "В доставке",
    "DELIVERED": "Доставлен",
    "CANCELLED": "Отменён",
    "не готов": "Новый",
}


def forwards(apps, schema_editor):
    Order = apps.get_model("shop", "Order")
    for old, new in STATUS_MAP.items():
        Order.objects.filter(status=old).update(status=new)


def backwards(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0016_add_cart_status"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]