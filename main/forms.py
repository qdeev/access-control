from django import forms
from django.core.exceptions import ValidationError
from .models import SupportCategory, SupportRequest


class ContactForm(forms.Form):
    title = forms.CharField(max_length=100, label="Тема обращения")
    category = forms.ModelChoiceField(
        queryset=SupportCategory.objects.all(), label="Категория", empty_label="Выберите категорию")
    status = forms.ChoiceField(label="Статус", choices=[
        ("pub", "Отправить администратору"), ("draft", "Сохранить как черновик"),
    ], widget=forms.RadioSelect, initial="pub")
    name = forms.CharField(max_length=100, label="Ваше имя")
    email = forms.EmailField(label="Ваш e-mail")
    message = forms.CharField(
        label="Описание проблемы",
        widget=forms.Textarea(attrs={"rows": 6, "minlength": "20"}),
    )

    def clean_title(self):
        title = self.cleaned_data["title"]
        if len(title.strip()) < 5:
            raise ValidationError("Тема должна содержать не менее 5 символов.")
        return title

    def clean_message(self):
        message = self.cleaned_data["message"]
        if len(message) < 20:
            raise ValidationError(
                "Описание проблемы должно содержать не менее 20 символов."
            )
        if "скрипт" in message.lower():
            raise ValidationError("В описании найдено запрещённое слово «скрипт».")
        return message

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get("title")
        if title and SupportRequest.objects.filter(title=title).exists():
            self.add_error("title", "Обращение с такой темой уже существует.")
        return cleaned_data
