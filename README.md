<p align="center"><strong>Shad0w1616 / discord-music-bot</strong></p>

<h1 align="center">Музыкальный бот для Discord</h1>

<p align="center">
  Асинхронный бот с CI/CD, развёртыванием в Docker и автоматическим откатом при сбое проверки готовности.
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/Python-3.13-306998?style=flat-square&amp;logo=python&amp;logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&amp;logo=docker&amp;logoColor=white">
  <img alt="Ansible" src="https://img.shields.io/badge/Ansible-1A1918?style=flat-square&amp;logo=ansible&amp;logoColor=white">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&amp;logo=githubactions&amp;logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&amp;logo=sqlite&amp;logoColor=white">
</p>

<p align="center">
  <a href="https://github.com/Shad0w1616/Discord-bot/actions/workflows/delivery.yml"><img alt="Статус сборки в GitHub Actions" src="https://github.com/Shad0w1616/Discord-bot/actions/workflows/delivery.yml/badge.svg?event=push"></a>
  <a href="#быстрый-запуск"><img alt="48 тестов прошли локально" src="https://img.shields.io/badge/%D1%82%D0%B5%D1%81%D1%82%D1%8B-48%20%D0%BF%D1%80%D0%BE%D1%88%D0%BB%D0%B8%20%D0%BB%D0%BE%D0%BA%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE-238636"></a>
</p>

<p align="center">
  <a href="#инженерные-решения">Инженерные решения</a>
  &nbsp;·&nbsp;
  <a href="#быстрый-запуск">Быстрый запуск</a>
  &nbsp;·&nbsp;
  <a href="#документация">Документация</a>
</p>

## Инженерные решения

| Возможность | Как реализовано |
| :--- | :--- |
| **Непрерывная интеграция** | При пуше и в pull request GitHub Actions запускает тесты, проверяет плейбук Ansible и собирает Docker-образ с меткой SHA коммита. |
| **Доставка по SSH** | Ansible передаёт проверенный образ на настроенный демо-сервер. Перед запуском сервер сверяет контрольную сумму архива и SHA коммита в образе. |
| **Проверка готовности и откат** | Скрипт доставки ждёт успешного ответа от `/health`. Если новая версия не проходит проверку, скрипт восстанавливает предыдущий образ, если он есть. |
| **Постоянные тома Docker** | Именованные тома сохраняют очередь и SQLite-плейлисты при замене контейнера и откате. |
| **Автоматические тесты** | Проверяют очереди, изоляцию плейлистов, подбор треков, маршрутизацию команд, готовность сервиса и откат. |

Доставка по SSH запускается вручную из основной ветки после включения и настройки демо-окружения.

```mermaid
flowchart TD
    CI["GitHub Actions проверяет коммит"] --> Build["Сборка Docker-образа с меткой SHA"]
    Build -->|"Ручной запуск доставки"| Ship["Ansible передаёт образ по SSH"]
    Ship --> Health{"Контейнер готов?"}
    Health -->|"Да"| Release["Записать SHA развёрнутой версии"]
    Health -->|"Нет"| Rollback["Восстановить предыдущий образ, если он есть"]
```

## Быстрый запуск

```sh
python demo.py
```

Демо восстанавливает сохранённую очередь, проверяет доступ к плейлисту по владельцу и имитирует музыкальную волну из двух треков. Достаточно Python 3.10 и стандартной библиотеки.

<details>
<summary>Запуск в Docker и проверка тестов</summary>

Запустите контейнер с изолированной сетью. Compose дождётся успешной проверки готовности.

```sh
docker compose up --build --wait
docker compose exec -T discord-bot-demo python demo.py
docker compose down
```

Для тестов используйте Python 3.13, как в Docker и CI.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

</details>

## Документация

| Раздел | Содержание |
| :--- | :--- |
| [Обзор архитектуры](#обзор-архитектуры) | Модули приложения и хранение данных |
| [Руководство по доставке](DEPLOYMENT.md) | Настройка GitHub Actions и SSH, доставка через Ansible и проверка версии |
| [Безопасность и ограничения публичной версии](#безопасность-и-ограничения-публичной-версии) | Сетевая изоляция, демонстрационные данные и отключённые интеграции |

### Обзор архитектуры

- [Команды Discord и элементы управления](cogs/) передают запросы асинхронному [плееру](music/player.py) и управляют [музыкальной волной](music/wave.py).
- [Хранилище очереди](music/storage.py) сохраняет треки в JSON. [Хранилище плейлистов](music/playlists.py) использует SQLite и разделяет списки по серверу и владельцу.
- [GitHub Actions](.github/workflows/delivery.yml) собирает образ, [Ansible](deploy/deploy.yml) доставляет его, а [скрипт развёртывания](deploy/release.py) запускает контейнер, проверяет готовность и при необходимости выполняет откат.

### Безопасность и ограничения публичной версии

Публичная сборка использует вымышленные ID и треки. Вход в Discord, синхронизация команд, голосовое подключение, стриминг, публикации по расписанию и запуск казино отключены. У контейнера нет доступа к внешней сети, а проверка готовности доступна через локальный интерфейс. Для доставки по SSH используются секреты окружения GitHub Actions. Локальному демо учётные данные не нужны.
