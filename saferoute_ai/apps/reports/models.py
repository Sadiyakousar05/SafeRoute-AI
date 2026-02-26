from django.db import models
from django.conf import settings

class Incident(models.Model):
    CRIME_TYPES = [
        ('Harassment', 'Harassment'),
        ('Theft', 'Theft'),
        ('Assault', 'Assault'),
        ('Unsafe Area', 'Unsafe Area'),
        ('Other', 'Other'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    crime_type = models.CharField(max_length=50, choices=CRIME_TYPES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=True) # Set to True for project demo visibility

    def __str__(self):
        return f"{self.crime_type} at {self.latitude}, {self.longitude}"

class PoliceStation(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    latitude = models.FloatField()
    longitude = models.FloatField()
    contact_number = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.name
