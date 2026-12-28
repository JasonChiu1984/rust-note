import sys
import struct

b = bytes.fromhex(sys.stdin.read())
if len(b) != 28:
    raise ValueError("ACK length")
kind, size, version, rx, tx, limit, chunks = struct.unpack("<4s6I", b)
if kind != b"ACKF" or size != len(b) or version != 0 or min(rx, tx) < 8192:
    raise ValueError("ACK fields")
print(f"RX {rx}  TX {tx}  MaxMessage {limit}  MaxChunk {chunks}")
