from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0005_order_due_date_order_order_type_order_paid_amount_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='cancellation_reason',
            field=models.TextField(blank=True, verbose_name='Bekor qilish sababi'),
        ),
        migrations.CreateModel(
            name='CancelledOrder',
            fields=[
            ],
            options={
                'verbose_name': 'Bekor qilingan Buyurtma',
                'verbose_name_plural': 'Bekor qilingan Buyurtmalar',
                'proxy': True,
                'indexes': [],
                'constraints': [],
            },
            bases=('orders.order',),
        ),
    ]
