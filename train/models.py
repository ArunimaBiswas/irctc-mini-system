from django.db import models
# Create your models here.

class Train(models.Model):
    train_no = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=50)
    destination = models.CharField(max_length=50)
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    running_days = models.CharField(
        max_length=20,
        help_text="Comma separated days e.g. Mon,Tue,Wed"
    )
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.train_no} - {self.name}"
