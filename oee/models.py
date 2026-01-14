from django.db import models

class OEERecord(models.Model):
    date = models.DateField()
    line = models.CharField(max_length=50)
    station = models.CharField(max_length=50)
    shift = models.CharField(max_length=20)
    availability = models.FloatField()
    performance = models.FloatField()
    quality = models.FloatField()
    oee = models.FloatField()

    class Meta:
        db_table = 'OEERecord'
        managed = False
