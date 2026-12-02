
import asyncio

# Use a compatible event loop on Windows.
if hasattr(asyncio, "WindowsSelectorEventLoopPolicy"):
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )

from sqlalchemy import text

from app.db.session import engine


async def check_database():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))

            print(
                "Database connection successful:",
                result.scalar()
            )

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(check_database())
