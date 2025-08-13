from django.db import models


class MyUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    password_hash = models.CharField(max_length=255)  # store hashed password

    def __str__(self):
        return self.username