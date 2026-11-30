from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    registered_at = models.DateTimeField("Дата регистрации", auto_now_add=True)

    class Meta(AbstractUser.Meta):
        db_table = "auth_user"

    def __str__(self):
        return self.get_full_name() or self.username
