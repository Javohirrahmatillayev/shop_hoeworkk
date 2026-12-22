from django.contrib.auth.backends import ModelBackend
from .models import CustomUser

class PhoneBackend(ModelBackend):
    def authenticate(self, request, phone_number=None, password=None, **kwargs):
        if not phone_number or password is None:
            return None
        try:
            user = CustomUser.objects.get(phone_number=phone_number)
        except CustomUser.DoesNotExist:
            return None

        # Bloklangan (is_active=False) foydalanuvchi kira olmaydi
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
