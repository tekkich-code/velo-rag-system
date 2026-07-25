import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import Message
from parser import run_parser_task
from config.settings import settings
from utils.logger import logger
from services.retrieval import search_in_db
from services.generation import generate_response_with_gemini
import os
from aiohttp import web
# тут твои остальные импорты (aiogram, utils и т.д.)
# === ФЕЙКОВЫЙ ВЕБ-СЕРВЕР ДЛЯ ОБХОДА RENDER ===
async def health_check(request):
    """Этот ответ будет получать cron-job, когда перейдет по ссылке"""
    return web.Response(text="Bot is running! All systems green.", content_type='text/plain')

async def start_web_server():
    """Настраиваем и запускаем сервер в фоне"""
    app = web.Application()
    app.router.add_get('/', health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    
    # Render сам решает, какой порт использовать, и передает его в os.environ.
    # На твоем домашнем ПК он по умолчанию займет 8080.
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"ВЕБ-СЕРВЕР: Запущен на порту {port}")
# ==============================================
# Инициализация бота и диспетчера
# Убедитесь, что BOT_TOKEN установлен в .env
if not settings.BOT_TOKEN:
    logger.critical("BOT_TOKEN не установлен в .env. Бот не может быть запущен.")
    exit(1)

bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    Обрабатывает команду /start.
    """
    if message.from_user:
        await message.answer(
            f"Привет, {message.from_user.full_name}. Найду любую запчасть или велосипед, на которую ты хочешь потратить зарплату. "
            "Просто напиши, что ты ищешь, и я постараюсь найти подходящие объявления."
        )
        logger.info(f"Пользователь {message.from_user.id} начал диалог.")
    else:
        logger.warning("Получено сообщение /start без информации о пользователе.")


@dp.message()
async def handle_text_message(message: Message) -> None:
    """
    Обрабатывает любые текстовые сообщения от пользователя.
    Выполняет поиск в БД и генерирует ответ с помощью Gemini.
    """
    if not message.text:
        logger.warning(f"Получено пустое текстовое сообщение от пользователя {message.from_user.id if message.from_user else 'N/A'}.")
        return

    user_query = message.text
    user_id = message.from_user.id if message.from_user else 'N/A'
    logger.info(f"Получен запрос от пользователя {user_id}: '{user_query}'")

    try:
        await message.answer("Ищу информацию по вашему запросу...")

        # 1. Retrieval: Поиск в базе данных
        retrieved_posts = await search_in_db(user_query)
        logger.info(f"Найдено {len(retrieved_posts)} постов для запроса '{user_query}'.")

        # 2. Generation: Генерация ответа с помощью Gemini
        response_text = await generate_response_with_gemini(user_query, retrieved_posts)
        logger.info(f"Сгенерирован ответ для запроса '{user_query}'.")

        await message.answer(response_text)

    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения от пользователя {user_id}: {e}", exc_info=True)
        await message.answer("Произошла непредвиденная ошибка. Пожалуйста, попробуйте еще раз позже.")

# === ФОНОВЫЙ ПАРСЕР ===
async def scheduled_parser():
    """Запускает парсер, а затем засыпает на 4 часа"""
    while True:
        try:
            logger.info("⏳ ЗАПУСК ПЛАНОВОГО СБОРА ОБЪЯВЛЕНИЙ...")
            await run_parser_task()
            logger.info("✅ СБОР ЗАВЕРШЕН. Следующий запуск через 4 часа.")
        except Exception as e:
            logger.error(f"Ошибка в фоновом парсере: {e}")
        
        # Засыпаем на 2 часа (2 часа * 60 минут * 60 секунд)
        await asyncio.sleep(2 * 3600) 

async def main() -> None:
    """
    Основная функция для запуска бота.
    """
    logger.info("Бот запускается...")
    # Удаление вебхуков (если использовались) и пропуск накопившихся обновлений
    asyncio.create_task(start_web_server())
    asyncio.create_task(scheduled_parser())
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
    logger.info("Бот остановлен.")


if __name__ == "__main__":
    # Убедимся, что логирование настроено до запуска бота
    # (setup_logging() вызывается при импорте utils.logger)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен вручную.")
    except Exception as e:
        logger.critical(f"Критическая ошибка при запуске бота: {e}", exc_info=True)
