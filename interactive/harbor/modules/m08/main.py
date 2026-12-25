from threading import BoundedSemaphore
import sys

_, steps = sys.argv
slots = BoundedSemaphore(8)
held = 0
trace = []
for step in steps:
    if step == "a":
        if slots.acquire(blocking=False):
            held += 1
            trace.append("A")
        else:
            trace.append("B")
    elif step == "r":
        if held:
            slots.release()
            held -= 1
            trace.append("R")
        else:
            trace.append("E")
    else:
        raise ValueError("use a or r")
print("".join(trace))
