from django import forms
from django.contrib.auth.forms import UserCreationForm


class AccountCreationForm(UserCreationForm):
    username = forms.RegexField(
        r"\A[a-zA-Z0-9][a-zA-Z0-9_-]{2,23}\Z",
        label="Taxallus",
        max_length=24,
        help_text="3–24 ta lotin harfi, raqam, pastki chiziq yoki tire.",
        widget=forms.TextInput(attrs={"autocomplete": "username", "autocapitalize": "none", "autofocus": True}),
        error_messages={"invalid": "Taxallus uchun 3–24 ta lotin harfi yoki raqamdan foydalan."},
    )

    def clean_username(self):
        name = self.cleaned_data["username"].lower()
        if name in {"admin", "administrator", "root", "owner", "vesna", "qirov"}:
            raise forms.ValidationError("Boshqa taxallus tanla.")
        if self._meta.model.objects.filter(username__iexact=name).exists():
            raise forms.ValidationError("Bu taxallus band. Boshqasini tanla.")
        return name
