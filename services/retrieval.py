import asyncpg
from config.settings import settings
from utils.logger import logger  # УБИЙЦА СЛЕПОТЫ

async def search_in_db(user_query: str, limit: int = 30) -> list:
    """Ищет релевантные объявления в Supabase PostgreSQL"""
    
    words = [w.lower() for w in user_query.split() if len(w) >= 2]
    stop_words = {
        "привет", "здравствуйте", "добрый", "день", "вечер", "пожалуйста",
        "ищу", "ищется", "куплю", "приобрету", "нужно", "нужен", "нужна", 
        "найти", "подскажите", "посоветуйте",
        "размер", "размера", "дюйм", "дюймов", "радиус", "рост", "роста",
        "на", "от", "до", "из", "за", "по", "для", "под", "как", "где", "мне"
    }
    words = [w for w in words if w not in stop_words]

    if not words:
        words = [user_query.lower()]

    try:
        conn = await asyncpg.connect(settings.DATABASE_URL, statement_cache_size=0)
        
        # --- 🕵️‍♂️ БЛОК ГЛУБОКОЙ ДИАГНОСТИКИ ---
        total_posts = await conn.fetchval("SELECT COUNT(*) FROM posts")
        logger.info(f"🛠 ДЕБАГ [СКОЛЬКО ВСЕГО ПОСТОВ В БАЗЕ]: {total_posts}")
        logger.info(f"🛠 ДЕБАГ [ЧТО ИЩЕМ]: {words}")
        # --------------------------------------

        conditions = []
        for i in range(1, len(words) + 1):
            conditions.append(f"LOWER(text) LIKE ${i}")
            
        where_clause = " AND ".join(conditions)
        
        sql_query = f"""
            SELECT text, link 
            FROM posts 
            WHERE {where_clause} 
            ORDER BY id DESC 
            LIMIT ${len(words) + 1}
        """
        
        params = [f"%{word}%" for word in words]
        params.append(limit)
        
        rows = await conn.fetch(sql_query, *params)
        logger.info(f"🛠 ДЕБАГ [СКОЛЬКО СОВПАДЕНИЙ НАЙДЕНО]: {len(rows)}")
        
        return [{"text": row["text"], "link": row["link"]} for row in rows]
        
    except Exception as e:
        logger.error(f"❌ ОШИБКА БАЗЫ ДАННЫХ: {e}")
        return []
    finally:
        if 'conn' in locals():
            await conn.close()