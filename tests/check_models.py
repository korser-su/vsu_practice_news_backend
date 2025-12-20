import asyncio

from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine


async def check_models():
    # SQLite в памяти — БД создаётся на лету
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=True,  # SQL
    )

    # Создаём все таблицы
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    print("✅ Все таблицы успешно созданы. Модели корректны.")


if __name__ == "__main__":
    asyncio.run(check_models())