import os
import logging
from categories import CATEGORIES
from database import set_monitoring

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

from database import init_db, add_listing
from goofish import search_goofish

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Goofish Parser запущен!\n\n"
        "/search слово — поиск товара\n"
        "/status — статус\n"
        "/help — помощь"
    )


async def async def help_command(update, context):
    await update.message.reply_text(
        "Команды Goofish Parser:\n\n"
        "/search nike — поиск по слову\n"
        "/clothes — одежда\n"
        "/shoes — обувь\n"
        "/accessories — аксессуары\n"
        "/status — статус"
    )(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/search nike — поиск Nike\n"
        "/search adidas — поиск Adidas\n"
        "/status — статус парсера"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Бот работает.\n"
        "База данных подключена."
    )


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Напиши слово для поиска.\nПример: /search nike"
        )
        return

    keywords = context.args

    message = await update.message.reply_text(
        "Ищу объявления на Goofish..."
    )

    try:
        items = await search_goofish(keywords)

        found = 0

        for item in items:
            if item.get("type") != "PRODUCT":
                continue

            item_id = (
                item.get("itemId")
                or item.get("listingId")
                or item.get("productId")
            )

            if not item_id:
                continue

            price = item.get("price")
            if price is None or float(price) > 2000:
                continue

            listing = {
                "id": str(item_id),
                "title": item.get("title") or "Без названия",
                "price": float(price),
                "url": item.get("url") or item.get("sourceUrl") or "",
                "category": "Поиск: " + " ".join(keywords)
            }

            is_new = await add_listing(listing)

            if is_new:
                await update.message.reply_text(
                    f"🛍 {listing['title']}\n"
                    f"💰 Цена: {listing['price']} CNY\n"
                    f"🔗 {listing['url']}"
                )
                found += 1

        await message.edit_text(
            f"Поиск завершён.\nНовых объявлений: {found}"
        )

    except Exception:
        logging.exception("Ошибка поиска")
        await message.edit_text(
            "Не удалось выполнить поиск. Проверь логи Railway."
        )


async def post_init(application):
    await init_db()
    logging.info("База данных подключена")
async def monitor_on(update, context):
    await set_monitoring(update.effective_user.id, True)
    await update.message.reply_text(
        "🔔 Мониторинг включён!"
    )


async def monitor_off(update, context):
    await set_monitoring(update.effective_user.id, False)
    await update.message.reply_text(
        "🔕 Мониторинг выключен!"
    )

def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")
        app.add_handler(CommandHandler("monitor_on", monitor_on))
app.add_handler(CommandHandler("monitor_off", monitor_off))

    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("search", search))
    async def category_search(update, context):
    category_key = update.message.text.replace("/", "")

    category = CATEGORIES.get(category_key)

    if not category:
        await update.message.reply_text("Категория не найдена.")
        return

    await update.message.reply_text(
        f"Выбрана категория: {category['name']}"
    )

    context.args = category["keywords"]
    await search(update, context)


app.add_handler(CommandHandler("clothes", category_search))
app.add_handler(CommandHandler("shoes", category_search))
app.add_handler(CommandHandler("accessories", category_search))

    app.run_polling()
    /monitor_on — включить мониторинг
/monitor_off — выключить мониторинг


if __name__ == "__main__":
    main()