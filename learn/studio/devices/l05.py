"""單一容器內的 OPC UA 實驗，僅回環連線。"""
import asyncio
import logging
from datetime import datetime, timezone
from asyncua import Client, Server, ua

URL = "opc.tcp://127.0.0.1:4840/harbor/"
URI = "urn:harbor:line1"


async def sample():
    server = Server()
    await server.init()
    server.set_endpoint(URL)
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    ns = await server.register_namespace(URI)
    pump = await server.nodes.objects.add_object(ns, "Pump1")
    await pump.add_variable(ua.NodeId("Temp", ns), "Temperature", 25.3)
    async with server:
        async with Client(URL) as client:
            index = await client.get_namespace_index(URI)
            node = client.get_node(ua.NodeId("Temp", index))
            data = await node.read_data_value()
            data.StatusCode.check()
            if data.Value is None or data.Value.VariantType != ua.VariantType.Double:
                raise ValueError("expected Double")
            stamp = data.SourceTimestamp
            if stamp is None or stamp.tzinfo is None:
                raise ValueError("missing source time")
            age = (datetime.now(timezone.utc) - stamp).total_seconds()
            if not 0 <= age <= 30:
                raise ValueError("stale or future source time")
            print(data.StatusCode.name, data.Value.Value, "°C")
            print("SourceTimestamp", data.SourceTimestamp)


logging.basicConfig(level=logging.ERROR)
asyncio.run(asyncio.wait_for(sample(), timeout=25))
