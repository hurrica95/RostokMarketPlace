# Размещение на Спринтхосте

Для отдельного пустого сайта с сертификатом HTTPS выберите Python 3.11 (uWSGI). Исходники и база должны находиться рядом с public_html, вне публичного каталога. Не размещайте архив проекта в публичной папке. Войдите по SSH и из каталога домена выполните команды, заменив example.org на свой домен.

```bash
cd ~/domains/example.org
git clone --branch django-marketplace --single-branch https://github.com/hurrica95/RostokMarketPlace.git rostok
cd rostok
bash deploy/setup.sh example.org
.venv/bin/python manage.py createsuperuser
```

Сценарий рассчитан на свежую установку с SQLite ≥ 3.31 и Python 3.11. При наличии чужих индексных файлов или настроек остановится. Статику отдаёт WhiteNoise, фотографии — веб-сервер из public_html/media. Для обновлений сохраняйте базу, .env и media, выполняйте миграции и collectstatic, затем обновляйте время изменения site.wsgi. Не запускайте начальную установку поверх чужого проекта.

Проверьте главную страницу без авторизации, подбор, админку, загрузку JPEG и отображение фото. HTTPS должен корректно определяться через WSGI. Если сайт перенаправляется по кругу, уточните у хостера способ передачи признака HTTPS. Не доверяйте произвольным заголовкам клиента. Настройки HSTS для всех поддоменов и preload не включены, поскольку затрагивают другие сайты домена.

Справка провайдера — [Django](https://help.sprinthost.ru/framework/django), [Python](https://help.sprinthost.ru/howto/python), [.htaccess](https://help.sprinthost.ru/howto/htaccess).
