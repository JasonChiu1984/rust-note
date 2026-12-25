with open("zone.txt", encoding="utf-8") as stream:
    stream.read(1)
if stream.closed:
    print("closed")
