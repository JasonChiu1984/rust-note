"""先讀完測試資料，生產者依序發送，每筆由唯一消費者決定。"""
import asyncio
import sys


async def run(values: list[int]) -> None:
    jobs: asyncio.Queue[int | None] = asyncio.Queue(maxsize=2)

    async def produce() -> None:
        for qty in values:
            await jobs.put(qty)
        await jobs.put(None)

    async with asyncio.TaskGroup() as group:
        group.create_task(produce())
        left = 10
        while (qty := await jobs.get()) is not None:
            ok = 0 < qty <= left
            if ok:
                left -= qty
            print("OK" if ok else "NO", left)


asyncio.run(run([int(s) for s in sys.stdin]))
