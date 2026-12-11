import asyncio

from sqlalchemy import text

from src.database.session import engine


async def main() -> None:
    try:
        async with engine.connect() as connection:
            version = await connection.scalar(text("SELECT version()"))
            print("Database connected successfully")
            print(version)
    except Exception as error:
        print("Error occurred while connecting to db")
        print(error)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
