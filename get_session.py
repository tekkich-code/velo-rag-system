import asyncio
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from config.settings import settings

async def main():
    print("Авторизуемся для получения StringSession...")
    # Создаем пустую текстовую сессию
    client = TelegramClient(StringSession(), settings.API_ID, settings.API_HASH)
    await client.start(phone=settings.PHONE_NUMBER)
    
    # Выводим ключ сессии в консоль
    session_string = client.session.save()
    print("\n" + "="*50)
    print("ТВОЙ СЕКРЕТНЫЙ КЛЮЧ СЕССИИ (никому не показывай):")
    print(session_string)
    print("="*50 + "\n")
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())