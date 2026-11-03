DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
PING = b"*1\r\n$4\r\nPING\r\n"

SET = b"*3\r\n$3\r\nSET\r\n$7\r\nsession\r\n$3\r\nabc\r\n"

GET = b"*2\r\n$3\r\nGET\r\n$7\r\nsession\r\n"

DEL = b"*2\r\n$3\r\nDEL\r\n$7\r\nsession\r\n"

EXPIRE = b"*3\r\n$6\r\nEXPIRE\r\n$7\r\nsession\r\n$2\r\n30\r\n"

TTL = b"*2\r\n$3\r\nTTL\r\n$7\r\nsession\r\n"

PTTL = b"*2\r\n$4\r\nPTTL\r\n$7\r\nsession\r\n"

PERSIST = b"*2\r\n$7\r\nPERSIST\r\n$7\r\nsession\r\n"

HSET = b"*6\r\n$4\r\nHSET\r\n$7\r\nuser:42\r\n$4\r\nname\r\n$4\r\nArun\r\n$3\r\nage\r\n$2\r\n25\r\n"

# SCAN = b"*2\r\n$4\r\nSCAN\r\n$1\r\n0\r\n"

SCAN = (
    b"*6\r\n"
    b"$4\r\nSCAN\r\n"
    b"$1\r\n0\r\n"
    b"$5\r\nMATCH\r\n"
    b"$7\r\nsession\r\n"
    b"$5\r\nCOUNT\r\n"
    b"$2\r\n10\r\n"
)
DEFAULT_TIMEOUT = 300

import asyncio
from client_buffer import Client_Buffer

async def main():
    reader, writer = await asyncio.open_connection(
        host="192.168.0.4",
        port=8001
    )

    try:
        print("Connected to server")

        writer.write(HSET)
        await writer.drain()
        print("Sent command")

        response_buffer = Client_Buffer()
        while True:
            data = await reader.read(4096)
            if not data:
                break

            response = response_buffer.buffer_writer(data)
            if response is not None:
                print(f"Server: {response}")
                break
    except (ConnectionError, OSError) as e:
        print(f"Connection error: {e}")

    finally:
        writer.close()
        await writer.wait_closed()
        print("Connection closed")


if __name__ == "__main__":
    asyncio.run(main())
