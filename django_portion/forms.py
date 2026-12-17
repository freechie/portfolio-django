from django import forms
from captcha.fields import CaptchaField, CaptchaTextInput

_INPUT_CLASS = (
    "w-full rounded-md border border-gray-300 dark:border-gray-600 "
    "bg-white dark:bg-gray-800 px-3 py-2 text-gray-900 dark:text-white "
    "focus:outline-none focus:ring-2 focus:ring-celestialblue-500"
)


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": _INPUT_CLASS, "placeholder": "Your name"}),
    )
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(attrs={"class": _INPUT_CLASS, "placeholder": "you@example.com"}),
    )
    subject = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": _INPUT_CLASS, "placeholder": "Subject"}),
    )
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(
            attrs={"rows": 5, "class": _INPUT_CLASS, "placeholder": "Write your message..."}
        ),
    )
    captcha = CaptchaField(
        label="Human Verification",
        widget=CaptchaTextInput(
            attrs={
                "class": _INPUT_CLASS,
                "placeholder": "Enter the characters shown",
            }
        ),
    )
