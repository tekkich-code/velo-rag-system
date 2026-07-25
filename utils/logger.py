import logging
import os

def setup_logging() -> None:
    """
    Настраивает логирование для приложения.
    Логи выводятся в консоль и сохраняются в файл 'logs/app.log'.
    """
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, "app.log")),
            logging.StreamHandler()
        ]
    )
    # Отключаем логирование Telethon на уровне DEBUG, чтобы не засорять консоль
    logging.getLogger('telethon').setLevel(logging.WARNING)

# Инициализация логирования при импорте
setup_logging()
logger = logging.getLogger(__name__)