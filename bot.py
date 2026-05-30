import asyncio
import os
import logging
import re
from dotenv import load_dotenv


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
load_dotenv()


LNG = os.getenv("LNG", "ru").lower()
TARGETS = [x.strip() for x in os.getenv("TARGETS", "157.22.183.63").split(",") if x.strip()]
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))

TG_TOKEN = os.getenv("BOT_TOKEN", "").strip()
TG_ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()]

DC_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
DC_CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "").strip()
DC_CHANNEL_ID = int(DC_CHANNEL_ID) if DC_CHANNEL_ID.isdigit() else None

server_states = {target: True for target in TARGETS}


LANG = {
    "ru": {
        "log_started": "Радар запущен. Мониторинг {count} целей.",
        "tg_alert_down": "🚨 <b>КРИТИЧЕСКАЯ ТРЕВОГА!</b>\n\nСервер <code>{target}</code> <b>НЕДОСТУПЕН</b>!\nПинг не проходит. Возможна авария.",
        "tg_alert_up": "✅ <b>ОТБОЙ ТРЕВОГИ!</b>\n\nСервер <code>{target}</code> снова <b>В СЕТИ</b>!",
        "dc_alert_down": "🚨 **КРИТИЧЕСКАЯ ТРЕВОГА!**\n\nСервер `{target}` **НЕДОСТУПЕН**!\nПинг не проходит. Возможна авария.",
        "dc_alert_up": "✅ **ОТБОЙ ТРЕВОГИ!**\n\nСервер `{target}` снова **В СЕТИ**!",
        "tg_started": "🛰 <b>Радар запущен!</b>\nМониторю цели:\n{targets}\n\nИнтервал проверок: {interval} сек.",
        "dc_started": "🛰 **Радар запущен!**\nМониторю цели:\n{targets}\n\nИнтервал проверок: {interval} сек.",
        "checking": "🔄 Опрашиваю серверы, жду ответа...",
        "tg_res_up": "✅ <code>{target}</code>: В сети (<b>{ping} ms</b>)",
        "tg_res_down": "❌ <code>{target}</code>: <b>Таймаут (Недоступен)</b>",
        "dc_res_up": "✅ `{target}`: В сети (**{ping} ms**)",
        "dc_res_down": "❌ `{target}`: **Таймаут (Недоступен)**",
        "tg_results": "<b>Результаты проверки связи:</b>\n\n{results}",
        "dc_results": "**Результаты проверки связи:**\n\n{results}",
        "btn_check": "📡 Проверить связь",
        "cmd_check": "!check",
        "cmd_start": "!start"
    },
    "en": {
        "log_started": "Radar started. Monitoring {count} targets.",
        "tg_alert_down": "🚨 <b>CRITICAL ALERT!</b>\n\nServer <code>{target}</code> is <b>UNREACHABLE</b>!\nPing failed.",
        "tg_alert_up": "✅ <b>ALERT RESOLVED!</b>\n\nServer <code>{target}</code> is <b>ONLINE</b> again!",
        "dc_alert_down": "🚨 **CRITICAL ALERT!**\n\nServer `{target}` is **UNREACHABLE**!\nPing failed.",
        "dc_alert_up": "✅ **ALERT RESOLVED!**\n\nServer `{target}` is **ONLINE** again!",
        "tg_started": "🛰 <b>Radar started!</b>\nMonitoring targets:\n{targets}\n\nCheck interval: {interval} sec.",
        "dc_started": "🛰 **Radar started!**\nMonitoring targets:\n{targets}\n\nCheck interval: {interval} sec.",
        "checking": "🔄 Pinging servers, awaiting response...",
        "tg_res_up": "✅ <code>{target}</code>: Online (<b>{ping} ms</b>)",
        "tg_res_down": "❌ <code>{target}</code>: <b>Timeout (Unreachable)</b>",
        "dc_res_up": "✅ `{target}`: Online (**{ping} ms**)",
        "dc_res_down": "❌ `{target}`: **Timeout (Unreachable)**",
        "tg_results": "<b>Connection check results:</b>\n\n{results}",
        "dc_results": "**Connection check results:**\n\n{results}",
        "btn_check": "📡 Check connection",
        "cmd_check": "!check",
        "cmd_start": "!start"
    }
}
L = LANG.get(LNG, LANG["en"])


async def check_ping(host: str) -> tuple[bool, str]:
    try:
        proc = await asyncio.create_subprocess_exec(
            "ping", "-c", "2", "-W", "2", host,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        is_alive = proc.returncode == 0

        ping_ms = "N/A"
        if is_alive:
            output = stdout.decode('utf-8', errors='ignore')
            match = re.search(r"(?:min/avg/max(?:/[a-z]+)?|round-trip min/avg/max(?:/[a-z]+)?)\s*=\s*([\d.]+)/([\d.]+)/", output)
            if match:
                ping_ms = match.group(2)
        return is_alive, ping_ms
    except Exception as e:
        logging.error(f"Ping execution error for {host}: {e}")
        return False, "N/A"


async def check_all_targets() -> list[tuple[str, bool, str]]:
    checks = await asyncio.gather(*(check_ping(target) for target in TARGETS))
    return [(target, is_alive, ping_ms) for target, (is_alive, ping_ms) in zip(TARGETS, checks)]


async def ping_monitor(bot_tg, client_dc):
    await asyncio.sleep(3)
    logging.info(L["log_started"].format(count=len(TARGETS)))

    while True:
        for target, is_alive, _ in await check_all_targets():
            was_online = server_states[target]

            if not is_alive and was_online:
                server_states[target] = False
                logging.warning(f"SERVER DOWN: {target}")

                # Telegram Alert
                if bot_tg:
                    from aiogram.enums import ParseMode
                    for admin_id in TG_ADMIN_IDS:
                        try:
                            await bot_tg.send_message(chat_id=admin_id, text=L["tg_alert_down"].format(target=target),
                                                      parse_mode=ParseMode.HTML)
                        except Exception as e:
                            logging.error(f"TG Alert failed for {admin_id}: {e}")

                # Discord Alert
                if client_dc and DC_CHANNEL_ID:
                    channel = client_dc.get_channel(DC_CHANNEL_ID)
                    if channel:
                        await channel.send(L["dc_alert_down"].format(target=target))

            elif is_alive and not was_online:
                server_states[target] = True
                logging.info(f"SERVER UP: {target}")

                if bot_tg:
                    from aiogram.enums import ParseMode
                    for admin_id in TG_ADMIN_IDS:
                        try:
                            await bot_tg.send_message(chat_id=admin_id, text=L["tg_alert_up"].format(target=target),
                                                      parse_mode=ParseMode.HTML)
                        except Exception as e:
                            logging.error(f"TG Alert failed for {admin_id}: {e}")

                if client_dc and DC_CHANNEL_ID:
                    channel = client_dc.get_channel(DC_CHANNEL_ID)
                    if channel:
                        await channel.send(L["dc_alert_up"].format(target=target))

        await asyncio.sleep(CHECK_INTERVAL)


bot_tg, dp = None, None
if TG_TOKEN:
    from aiogram import Bot, Dispatcher, F
    from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
    from aiogram.filters import Command
    from aiogram.enums import ParseMode

    bot_tg = Bot(token=TG_TOKEN)
    dp = Dispatcher()

    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=L["btn_check"])]], resize_keyboard=True)


    @dp.message(Command("start"))
    async def tg_cmd_start(message: Message):
        if message.from_user.id not in TG_ADMIN_IDS: return
        targets_str = "\n".join([f"• <code>{t}</code>" for t in TARGETS])
        await message.answer(L["tg_started"].format(targets=targets_str, interval=CHECK_INTERVAL), reply_markup=kb,
                             parse_mode=ParseMode.HTML)


    @dp.message(F.text == L["btn_check"])
    async def tg_manual_check(message: Message):
        if message.from_user.id not in TG_ADMIN_IDS: return
        msg = await message.answer(L["checking"], parse_mode=ParseMode.HTML)
        results = []
        for target, is_alive, ping_ms in await check_all_targets():
            results.append(L["tg_res_up"].format(target=target, ping=ping_ms) if is_alive else L["tg_res_down"].format(
                target=target))
        await msg.edit_text(L["tg_results"].format(results="\n".join(results)), parse_mode=ParseMode.HTML)


client_dc = None
if DC_TOKEN:
    import discord

    intents = discord.Intents.default()
    intents.message_content = True
    client_dc = discord.Client(intents=intents)


    @client_dc.event
    async def on_ready():
        logging.info(f"Discord logged in as {client_dc.user}")


    @client_dc.event
    async def on_message(message):
        if message.author == client_dc.user or (DC_CHANNEL_ID and message.channel.id != DC_CHANNEL_ID):
            return

        if message.content == L["cmd_start"]:
            targets_str = "\n".join([f"• `{t}`" for t in TARGETS])
            await message.channel.send(L["dc_started"].format(targets=targets_str, interval=CHECK_INTERVAL))

        elif message.content == L["cmd_check"]:
            msg = await message.channel.send(L["checking"])
            results = []
            for target, is_alive, ping_ms in await check_all_targets():
                results.append(
                    L["dc_res_up"].format(target=target, ping=ping_ms) if is_alive else L["dc_res_down"].format(
                        target=target))
            await msg.edit(content=L["dc_results"].format(results="\n".join(results)))


async def main():
    tasks = [asyncio.create_task(ping_monitor(bot_tg, client_dc))]

    if bot_tg:
        await bot_tg.delete_webhook(drop_pending_updates=True)
        tasks.append(asyncio.create_task(dp.start_polling(bot_tg)))
        logging.info("Telegram Bot Task queued.")

    if client_dc:
        tasks.append(asyncio.create_task(client_dc.start(DC_TOKEN)))
        logging.info("Discord Bot Task queued.")

    if not bot_tg and not client_dc:
        logging.error("No valid tokens provided. Monitoring without UI.")

    await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
