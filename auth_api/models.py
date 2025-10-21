from django.db import models

class PasswordResetToken(models.Model):
    email = models.CharField(max_length=254, primary_key=True)  # 1 registro por email
    token = models.CharField(max_length=4)  # 0000-9999
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.token} @ {self.created_at}"
