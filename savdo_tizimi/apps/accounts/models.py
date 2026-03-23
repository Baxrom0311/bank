from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Tizim foydalanuvchisi.
    AbstractUser dan meros olamiz — username, password, email allaqachon bor.
    Role qo'shamiz: admin, seller, viewer.
    """

    class Role(models.TextChoices):
        ADMIN  = 'admin',  'Administrator'
        SELLER = 'seller', 'Sotuvchi'
        VIEWER = 'viewer', 'Kuzatuvchi'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.SELLER,
        verbose_name='Rol',
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Telefon',
    )

    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_seller(self):
        return self.role == self.Role.SELLER
