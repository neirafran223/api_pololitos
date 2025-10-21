from random import randint
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import PasswordResetToken
from .serializers import (
    ForgotPasswordSerializer,
    VerifyTokenSerializer,
    ResetPasswordSerializer
)

User = get_user_model()

@csrf_exempt
@api_view(['POST'])
def forgot_password(request):
    """
    POST { "email": "user@mail.com" }
    - Si el usuario existe, genera/actualiza token (4 dígitos).
    - Envía el token por correo (Gmail SMTP).
    - Devuelve siempre mensaje genérico.
    """
    serializer = ForgotPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data['email'].strip().lower()

    try:
        User.objects.get(email=email)
    except User.DoesNotExist:
        # Mensaje genérico: no revelar existencia
        return Response({"message": "Si el email existe, se envió un código."}, status=status.HTTP_200_OK)

    token = f"{randint(0, 9999):04d}"
    PasswordResetToken.objects.update_or_create(email=email, defaults={"token": token})

    subject = "Restablecimiento de contraseña - Pololitos"
    message = (
        f"Hola,\n\n"
        f"Tu código de verificación es: {token}\n"
        f"Este código expirará en 10 minutos.\n\n"
        f"Si no solicitaste este código, ignora este mensaje.\n\n"
        f"Saludos,\n"
        f"Equipo Pololitos"
    )
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', settings.EMAIL_HOST_USER)
    try:
        send_mail(subject, message, from_email, [email], fail_silently=False)
    except Exception:
        # No revelamos detalles por seguridad
        return Response({"message": "Si el email existe, se envió un código."}, status=status.HTTP_200_OK)

    return Response({"message": "Si el email existe, se envió un código."}, status=status.HTTP_200_OK)


@csrf_exempt
@api_view(['POST'])
def verify_reset_token(request):
    """
    POST { "email": "...", "token": "1234" }
    - Verifica que el token exista para ese email (no lo consume).
    """
    serializer = VerifyTokenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data['email'].strip().lower()
    token = serializer.validated_data['token']

    try:
        PasswordResetToken.objects.get(email=email, token=token)
    except PasswordResetToken.DoesNotExist:
        return Response({"detail": "Código inválido o expirado."}, status=status.HTTP_400_BAD_REQUEST)

    return Response({"message": "Código válido."}, status=status.HTTP_200_OK)


@csrf_exempt
@api_view(['POST'])
def reset_password(request):
    """
    POST { "email": "...", "token": "1234", "password": "...", "password_confirmation": "..." }
    - Verifica token.
    - Cambia contraseña del usuario.
    - Elimina el token (invalida).
    """
    serializer = ResetPasswordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data['email'].strip().lower()
    token = serializer.validated_data['token']
    new_password = serializer.validated_data['password']

    try:
        prt = PasswordResetToken.objects.get(email=email, token=token)
    except PasswordResetToken.DoesNotExist:
        return Response({"detail": "Código inválido o expirado."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"detail": "Usuario no encontrado."}, status=status.HTTP_404_NOT_FOUND)

    user.set_password(new_password)
    user.save()

    prt.delete()  # invalidar token

    return Response({"message": "Contraseña actualizada con éxito"}, status=status.HTTP_200_OK)
