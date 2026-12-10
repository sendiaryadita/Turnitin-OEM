from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class PasswordCharacterValidator:
    """Require the character classes shown on the registration form."""

    def validate(self, password, user=None):
        if not any("A" <= char <= "Z" for char in password):
            raise ValidationError(
                _("Password harus memuat minimal satu huruf besar (A–Z)."),
                code="password_no_uppercase",
            )
        if not any("a" <= char <= "z" for char in password):
            raise ValidationError(
                _("Password harus memuat minimal satu huruf kecil (a–z)."),
                code="password_no_lowercase",
            )
        if not any("0" <= char <= "9" for char in password):
            raise ValidationError(
                _("Password harus memuat minimal satu angka (0–9)."),
                code="password_no_digit",
            )

    def get_help_text(self):
        return _("Password harus memuat huruf besar, huruf kecil, dan angka.")
