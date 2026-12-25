import asyncio


async def work() -> int:
    return 42


async def main() -> None:
    task = asyncio.create_task(work())
    result = await task
    print(result)


asyncio.run(main())
