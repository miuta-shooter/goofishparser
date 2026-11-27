import aiosqlite

DB_NAME = "goofish.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id TEXT PRIMARY KEY,
                title TEXT,
                price REAL,
                url TEXT,
                category TEXT
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                user_id INTEGER PRIMARY KEY,
                monitoring INTEGER DEFAULT 0
            )
        """)

        await db.commit()


async def add_listing(listing):
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("""
                INSERT INTO listings
                (id, title, price, url, category)
                VALUES (?, ?, ?, ?, ?)
            """, (
                listing["id"],
                listing["title"],
                listing["price"],
                listing["url"],
                listing["category"]
            ))
            await db.commit()
            return True
        except aiosqlite.IntegrityError:
            return False


async def set_monitoring(user_id, enabled):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO settings (user_id, monitoring)
            VALUES (?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET monitoring = excluded.monitoring
        """, (user_id, int(enabled)))
        await db.commit()


async def get_monitoring_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT user_id FROM settings WHERE monitoring = 1"
        )
        return [row[0] for row in await cursor.fetchall()]