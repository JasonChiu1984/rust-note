import asyncio


async def main() -> None:
    q: asyncio.Queue[int | None] = asyncio.Queue(maxsize=2)
    await q.put(0)
    await q.put(None)
    while (value := await q.get()) is not None:
        print(value)
    print("closed")


asyncio.run(main())
