# Radar Bot

[Русский](#русский) | [English](#english)

Репозиторий: [cyberianin/Radar_Bot](https://github.com/cyberianin/Radar_Bot)

Docker runtime / Среда Docker: **Python 3.11** (`Dockerfile`).

Maintainer: [cyberianin](https://github.com/cyberianin).

---

## Русский

**Radar Bot** - легковесный внешний радар для мониторинга серверов, сервисов и сайтов. Он регулярно пингует заданные IP-адреса или домены и отправляет уведомления в **Telegram** и/или **Discord**, когда цель становится недоступной или возвращается в сеть.

Главная идея проекта: держать мониторинг **на отдельном сервере**, который не зависит от основного. Тогда, если основной сервер упадет, радар останется живым и сможет сообщить о проблеме.

Проект отлично подходит для работы в связке со **Smotritel**:
[cyberianin/smotritel](https://github.com/cyberianin/smotritel)

### Возможности

- Мониторинг нескольких IP-адресов и доменов одновременно.
- Уведомления в Telegram, Discord или сразу в обе платформы.
- Автоматические проверки по заданному интервалу.
- Ручная проверка доступности через Telegram-кнопку или Discord-команду.
- Отображение latency/ping в миллисекундах при ручной проверке.
- Поддержка русского и английского языка через переменную `LNG`.
- Запуск в Docker без установки Python-зависимостей на хост.

### Рекомендуемая схема использования

Лучше всего запускать Radar Bot **не на том же сервере**, который он проверяет.

Рекомендуемая схема:

```text
Отдельный VPS / внешний сервер
        |
        | ping / ICMP
        v
Основной сервер / сайт / сервис
        |
        v
Smotritel или другой основной сервис
```

Например:

- основной сервер: на нем работает сайт, API, бот или [Smotritel](https://github.com/cyberianin/smotritel);
- отдельный сервер: на нем запущен Radar Bot;
- Radar Bot пингует основной сервер и отправляет тревогу, если он пропал из сети.

Такой вариант надежнее, чем мониторинг "самого себя" на основном сервере.

### Требования

На сервере должны быть установлены:

- Git
- Docker
- Docker Compose

### Быстрый старт

1. Склонируйте репозиторий:

```bash
git clone git@github.com:cyberianin/Radar_Bot.git
cd Radar_Bot
```

2. Создайте конфигурацию из примера:

```bash
cp .env.example .env
```

3. Откройте `.env` и заполните свои значения:

```bash
nano .env
```

4. Соберите и запустите контейнер:

```bash
docker compose up -d --build
```

Если на сервере используется старая версия Docker Compose, команда может быть такой:

```bash
docker-compose up -d --build
```

5. Посмотрите логи:

```bash
docker compose logs -f
```

или:

```bash
docker-compose logs -f
```

### Настройка `.env`

Пример конфигурации:

```env
LNG=ru
TARGETS=1.1.1.1, google.com, example.com
CHECK_INTERVAL=60

BOT_TOKEN=
ADMIN_IDS=123456789

DISCORD_TOKEN=
DISCORD_CHANNEL_ID=
```

Описание переменных:

| Переменная | Описание |
| --- | --- |
| `LNG` | Язык интерфейса: `ru` или `en`. |
| `TARGETS` | IP-адреса и домены для мониторинга через запятую. |
| `CHECK_INTERVAL` | Интервал автоматических проверок в секундах. |
| `BOT_TOKEN` | Токен Telegram-бота. Можно оставить пустым, если Telegram не нужен. |
| `ADMIN_IDS` | Telegram ID администраторов через запятую. Только они получают уведомления и могут пользоваться командами. |
| `DISCORD_TOKEN` | Токен Discord-бота. Можно оставить пустым, если Discord не нужен. |
| `DISCORD_CHANNEL_ID` | ID текстового Discord-канала для уведомлений. |

### Telegram

1. Создайте бота через [@BotFather](https://t.me/BotFather).
2. Скопируйте токен в `BOT_TOKEN`.
3. Узнайте свой Telegram ID и укажите его в `ADMIN_IDS`.
4. Запустите контейнер.
5. Напишите боту `/start`.

В Telegram появится кнопка ручной проверки доступности целей.

### Discord

1. Создайте Discord-приложение и бота в Discord Developer Portal.
2. Включите нужные intents для чтения сообщений, если используете команды.
3. Добавьте бота на сервер.
4. Укажите токен в `DISCORD_TOKEN`.
5. Укажите ID канала в `DISCORD_CHANNEL_ID`.

Доступные команды в Discord:

```text
!start
!check
```

### Управление контейнером

Остановить:

```bash
docker compose down
```

Перезапустить:

```bash
docker compose restart
```

Пересобрать после обновления кода:

```bash
docker compose up -d --build
```

Проверить статус:

```bash
docker compose ps
```

### Обновление

```bash
git pull
docker compose up -d --build
```

### Важные замечания

- Бот использует обычный `ping`, поэтому на сервере должен быть разрешен исходящий ICMP-трафик.
- Некоторые хостинги, CDN или firewall-настройки могут блокировать ping. В таком случае цель может считаться недоступной, даже если HTTP-сайт открывается.
- Для надежного мониторинга запускайте Radar Bot на отдельном VPS, в другой сети или хотя бы у другого провайдера.
- Не публикуйте `.env`: в нем хранятся токены.

---

## English

**Radar Bot** is a lightweight external radar for monitoring servers, services, and websites. It regularly pings configured IP addresses or domains and sends alerts to **Telegram** and/or **Discord** when a target goes down or comes back online.

The recommended setup is to run this bot on a **separate server**, independent from the main server you monitor. If the main server fails, the radar stays online and can still notify you.

It works especially well together with **Smotritel**:
[cyberianin/smotritel](https://github.com/cyberianin/smotritel)

### Features

- Monitor multiple IP addresses and domains at the same time.
- Send alerts to Telegram, Discord, or both.
- Run automatic checks on a configurable interval.
- Trigger manual checks from Telegram or Discord.
- Show latency/ping in milliseconds during manual checks.
- Built-in Russian and English localization via `LNG`.
- Docker-based deployment.

### Recommended Setup

Run Radar Bot **outside** the server it monitors.

Recommended layout:

```text
Separate VPS / external server
        |
        | ping / ICMP
        v
Main server / website / service
        |
        v
Smotritel or another main service
```

Example:

- main server: runs your website, API, bot, or [Smotritel](https://github.com/cyberianin/smotritel);
- separate server: runs Radar Bot;
- Radar Bot pings the main server and sends an alert when it becomes unreachable.

This is more reliable than monitoring a server from itself.

### Requirements

Install these on your server:

- Git
- Docker
- Docker Compose

### Quick Start

1. Clone the repository:

```bash
git clone git@github.com:cyberianin/Radar_Bot.git
cd Radar_Bot
```

2. Create the environment file:

```bash
cp .env.example .env
```

3. Edit `.env`:

```bash
nano .env
```

4. Build and start the container:

```bash
docker compose up -d --build
```

For older Docker Compose versions:

```bash
docker-compose up -d --build
```

5. View logs:

```bash
docker compose logs -f
```

or:

```bash
docker-compose logs -f
```

### `.env` Configuration

Example:

```env
LNG=en
TARGETS=1.1.1.1, google.com, example.com
CHECK_INTERVAL=60

BOT_TOKEN=
ADMIN_IDS=123456789

DISCORD_TOKEN=
DISCORD_CHANNEL_ID=
```

Variables:

| Variable | Description |
| --- | --- |
| `LNG` | Interface language: `ru` or `en`. |
| `TARGETS` | Comma-separated IP addresses and domains to monitor. |
| `CHECK_INTERVAL` | Automatic check interval in seconds. |
| `BOT_TOKEN` | Telegram bot token. Leave empty to disable Telegram. |
| `ADMIN_IDS` | Comma-separated Telegram admin IDs. Only these users receive alerts and can use commands. |
| `DISCORD_TOKEN` | Discord bot token. Leave empty to disable Discord. |
| `DISCORD_CHANNEL_ID` | Discord text channel ID for alerts. |

### Telegram

1. Create a bot using [@BotFather](https://t.me/BotFather).
2. Put the token into `BOT_TOKEN`.
3. Get your Telegram user ID and put it into `ADMIN_IDS`.
4. Start the container.
5. Send `/start` to the bot.

Telegram will show a manual check button.

### Discord

1. Create a Discord application and bot in the Discord Developer Portal.
2. Enable the required message intents if you want to use commands.
3. Add the bot to your server.
4. Put the bot token into `DISCORD_TOKEN`.
5. Put the target channel ID into `DISCORD_CHANNEL_ID`.

Available Discord commands:

```text
!start
!check
```

### Container Management

Stop:

```bash
docker compose down
```

Restart:

```bash
docker compose restart
```

Rebuild after code changes:

```bash
docker compose up -d --build
```

Check status:

```bash
docker compose ps
```

### Update

```bash
git pull
docker compose up -d --build
```

### Notes

- The bot uses regular `ping`, so outgoing ICMP traffic must be allowed.
- Some hosting providers, CDNs, or firewall rules block ping. In that case, a target may look unreachable even if the HTTP website still opens.
- For reliable monitoring, run Radar Bot on a separate VPS, in another network, or with another provider.
- Do not publish `.env`: it contains secrets and tokens.
