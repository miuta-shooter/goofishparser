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