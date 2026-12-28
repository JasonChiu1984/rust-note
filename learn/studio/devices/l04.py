"""本機 Modbus TCP。只允許讀取模擬設備的第一個保持暫存器。"""
import asyncio
import struct


async def device(reader, writer):
    try:
        request = await reader.readexactly(12)
        tid, pid, length, unit, fn, start, count = struct.unpack(">HHHBBHH", request)
        if (pid, length, unit, fn) != (0, 6, 1, 3):
            return
        pdu = (struct.pack(">BBH", 3, 2, 253) if (start, count) == (0, 1)
               else bytes([0x83, 2]))
        writer.write(struct.pack(">HHHB", tid, 0, len(pdu) + 1, unit) + pdu)
        await writer.drain()
    finally:
        writer.close()
        await writer.wait_closed()


async def read_temperature():
    server = await asyncio.start_server(device, "127.0.0.1", 0)
    async with server:
        port = server.sockets[0].getsockname()[1]
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        try:
            start = 0  # 改為 1，觀察例外碼 02
            writer.write(struct.pack(">HHHBBHH", 7, 0, 6, 1, 3, start, 1))
            await writer.drain()
            header = await reader.readexactly(7)
            tid, proto, size, unit = struct.unpack(">HHHB", header)
            if (tid, proto, unit) != (7, 0, 1) or size not in (3, 5):
                raise ValueError("MBAP header")
            payload = await reader.readexactly(size - 1)
            print((header + payload).hex(" "))
            if size == 3 and payload[0] == 0x83:
                raise ValueError(f"Modbus exception {payload[1]:02X}")
            if size != 5 or payload[:2] != b"\x03\x02":
                raise ValueError("function or byte count")
            raw = int.from_bytes(payload[2:], "big", signed=True)
            print(f"{raw / 10:.1f} °C")
        finally:
            writer.close()
            await writer.wait_closed()


asyncio.run(asyncio.wait_for(read_temperature(), timeout=5))
