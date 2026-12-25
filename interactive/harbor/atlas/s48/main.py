import asyncio


async def main() -> None:
    q = asyncio.Queue(maxsize=1)
    await q.put(7)
    value = await q.get()
    print(value)


asyncio.run(main())
