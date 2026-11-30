# Система контроля доступа

Учебный Django-проект: сотрудники, устройства, события доступа и обращения. Регистрация, личные обращения, разрешения на просмотр и проверка доступа к объектам, защита входа django-axes.

## Локальный запуск

Установите совместимую версию Python и PostgreSQL, создайте пустую базу и пользователя. Затем:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
$env:DJANGO_DEBUG = "true"
$env:PGDATABASE = "access_control_db"
$env:PGUSER = "postgres"
$env:PGPASSWORD = "ваш-пароль"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Все параметры перечислены в `.env.example`. Можно скопировать пример в `.env`. Настройки читаются из окружения, затем `.env.local` и `.env`; существующие переменные окружения имеют приоритет. Не публикуйте пароли и SECRET_KEY.

## Проверка

```powershell
python manage.py test main --settings=access_control.test_settings
```

Нужна установленная переменная DJANGO_SECRET_KEY. Тесты используют временную SQLite, рабочую PostgreSQL не затрагивают.

## Страницы

- `/accounts/register/`, `/accounts/login/`: регистрация и вход.
- `/my-requests/`: собственные и доступные обращения.
- `/contact/`: создание обращения.
- `/admin/`: управление данными и выдача разрешений.
- Выход выполняется POST-запросом с CSRF.

## Данные и миграции

Базы, резервные копии, сессии, отчёты и экспериментальные уязвимые обработчики в репозиторий не входят. На новой базе `migrate` создаёт пользователей, таблицы и начальные категории; администратора создайте самостоятельно.

Миграция `users.0001_initial` умеет создавать таблицу на чистой базе и сохраняет имя `auth_user`. Перенос уже существующей базы со стандартной моделью пользователя требует отдельного поэтапного перехода до изменения AUTH_USER_MODEL; не применяйте такую замену вслепую к старой базе.

## Публикация

На хостинге задайте постоянный DJANGO_SECRET_KEY, DJANGO_DEBUG=false, DJANGO_ALLOWED_HOSTS и DJANGO_CSRF_TRUSTED_ORIGINS для своего HTTPS-домена, а также параметры удалённой PostgreSQL. Настройка WSGI-сервера, статики и переноса данных выполняется отдельно при развёртывании.

## Neon PostgreSQL

Для существующего проекта выполните `npx neon login`, затем `npx neon env pull --service postgres`. CLI сохранит `DATABASE_URL` в `.env.local`. Django использует этот URL (включая параметры SSL) вместо PGHOST/PGUSER и остальных PG-переменных. Файлы окружения и `.neon` исключены из Git. Задайте DJANGO_SECRET_KEY, выполните `python manage.py migrate`, затем `python manage.py runserver`. На хостинге задайте DATABASE_URL в настройках окружения. Локальные данные автоматически в Neon не переносятся.

## Render

Build: `bash build.sh`. Start: `python manage.py migrate --noinput && gunicorn access_control.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120`. Environment: DATABASE_URL, DJANGO_SECRET_KEY, DJANGO_DEBUG=false. RENDER_EXTERNAL_HOSTNAME is supplied by Render and configures allowed hosts, trusted CSRF origins and HTTPS. Static files use WhiteNoise.
