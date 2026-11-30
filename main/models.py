from django.db import models
from django.conf import settings


class Person(models.Model):
    full_name = models.CharField("ФИО", max_length=150)
    department = models.CharField("Подразделение", max_length=100)
    is_active = models.BooleanField("Доступ активен", default=True)
    created_at = models.DateTimeField("Дата регистрации", auto_now_add=True)

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["full_name"]


class Device(models.Model):
    name = models.CharField("Название", max_length=100)
    location = models.CharField("Расположение", max_length=150)
    is_online = models.BooleanField("Устройство активно", default=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Устройство"
        verbose_name_plural = "Устройства"


class AccessEvent(models.Model):
    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="access_events",
        verbose_name="Сотрудник",
    )
    device = models.ForeignKey(
        Device,
        on_delete=models.PROTECT,
        related_name="access_events",
        verbose_name="Устройство",
    )
    timestamp = models.DateTimeField("Дата и время", auto_now_add=True)
    is_granted = models.BooleanField("Доступ разрешён", default=False)

    def __str__(self):
        return f"{self.person} — {self.device} — {self.timestamp}"

    class Meta:
        verbose_name = "Событие доступа"
        verbose_name_plural = "События доступа"
        ordering = ["-timestamp"]

class SupportCategory(models.Model):
    name = models.CharField("Название", max_length=50, unique=True)
    slug = models.SlugField("Слаг", max_length=50, unique=True)

    class Meta:
        verbose_name = "Категория обращений"
        verbose_name_plural = "Категории обращений"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SupportRequest(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name="support_requests", verbose_name="Владелец")
    title = models.CharField("Тема", max_length=100, unique=True)
    message = models.TextField("Описание проблемы")
    category = models.ForeignKey(SupportCategory, on_delete=models.PROTECT,
                                 related_name="requests", verbose_name="Категория")
    status = models.CharField("Статус", max_length=10,
        choices=[("pub", "Отправлено"), ("draft", "Черновик")], default="draft")
    name = models.CharField("Имя", max_length=100)
    email = models.EmailField("Электронная почта")
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    class Meta:
        verbose_name = "Обращение"
        verbose_name_plural = "Обращения"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"


class RequestAccess(models.Model):
    request = models.ForeignKey(SupportRequest, on_delete=models.CASCADE, related_name="grants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    can_edit = models.BooleanField("Можно редактировать", default=False)

    class Meta:
        verbose_name = "Доступ к обращению"
        verbose_name_plural = "Доступ к обращениям"
        constraints = [models.UniqueConstraint(fields=["request", "user"], name="unique_request_user")]

    def __str__(self):
        return f"{self.user} → {self.request}"
