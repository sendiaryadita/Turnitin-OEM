from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("detector", "0002_analysisjob_progress_percent_and_more")]

    operations = [
        migrations.AddField(
            model_name="analysisjob",
            name="exclude_quotes",
            field=models.BooleanField(default=True),
        ),
    ]
