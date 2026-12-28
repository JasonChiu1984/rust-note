import sys
import struct

b = bytes.fromhex(sys.stdin.read())
if len(b) < 7:
    raise ValueError("MBAP")
tid, pid, n, unit = struct.unpack(">HHHB", b[:7])
if (tid, pid, unit) != (7, 0, 1) or len(b) != n + 6:
    raise ValueError("MBAP")
if n == 3 and b[7] == 0x83:
    raise ValueError(f"Modbus exception {b[8]:02X}")
if n != 5 or b[7:9] != bytes([3, 2]):
    raise ValueError("byte count")
print(f"{struct.unpack('>h', b[9:])[0]/10:.1f} °C")
