import secrets

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Company


@receiver(post_save, sender=User)
def create_company_profile(sender, instance, created, **kwargs):
    if not created:
        return

    Company.objects.get_or_create(
        user=instance,
        defaults={
            'company_name': instance.email or instance.username,
            'api_key': secrets.token_urlsafe(32),
            'role': Company.Role.CLIENT,
        },
    )