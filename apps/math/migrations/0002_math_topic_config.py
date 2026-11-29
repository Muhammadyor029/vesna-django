from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('math', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='mathtopic',
            name='config',
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
