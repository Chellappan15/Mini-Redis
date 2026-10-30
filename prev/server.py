import selectors
import socket
import sys
import types
from typing import Optional
from resp2_parser import command_parser
from commands import execute_commands, initialize_storage
import asyncio

sel = selectors.DefaultSelector()

async def close_connection(sock: socket.socket, data: types.SimpleNamespace) -> None:
    """Unregister and close a client connection."""
    try:
        sel.unregister(sock)
    except KeyError:
        pass
    sock.close()
    print(f"Closing connection to {data.addr}")

async def accept_wrapper(sock: socket.socket) -> None:
    """Accept one ready client and register it with the selector."""
    try:
        conn, addr = sock.accept()
    except BlockingIOError:
        return

    print(f"Accepted connection from {addr}")
    conn.setblocking(False)
    data = types.SimpleNamespace(addr=addr, inb=b"", outb=b"")
    sel.register(conn, selectors.EVENT_READ, data=data)

async def service_connection(key: selectors.SelectorKey, mask: int) -> None:
    """Read from and write to a client connection when it is ready."""
    sock = key.fileobj
    data = key.data

    if mask & selectors.EVENT_READ:
        try:
            recv_data = sock.recv(1024)
        except (ConnectionResetError, OSError):
            await close_connection(sock, data)
            return

        if not recv_data:
            await close_connection(sock, data)
            return

        data.inb += recv_data

        result = command_parser(data.inb)
        print("Received:", repr(data.inb))
        print("Parsed:", result)
        if result is None:
            # Command is incomplete.
            # Keep data.inb and wait for more bytes.
            pass
        else:
            # Complete command: execute it.
            result = await execute_commands(result)
            data.outb += result
            data.inb = b""
            sel.modify(sock, selectors.EVENT_READ | selectors.EVENT_WRITE, data=data)

    if mask & selectors.EVENT_WRITE and data.outb:
        try:
            sent = sock.send(data.outb)
            print(f"Sent {sent} bytes: {data.outb[:sent]!r}")
        except (ConnectionResetError, OSError):
            await close_connection(sock, data)
            return

        data.outb = data.outb[sent:]
        if not data.outb:
            sel.modify(sock, selectors.EVENT_READ, data=data)

async def serve(host: str, port: int) -> None:
    """Run the server until interrupted."""
    initialize_storage()
    lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    lsock.bind((host, port))
    lsock.listen()
    lsock.setblocking(False)
    sel.register(lsock, selectors.EVENT_READ, data=None)

    print(f"Listening on {lsock.getsockname()}")
    try:
        while True:
            for key, mask in sel.select(timeout=None):
                if key.data is None:
                    await accept_wrapper(key.fileobj)
                else:
                    await service_connection(key, mask)
    except KeyboardInterrupt:
        print("Caught keyboard interrupt, exiting")
    finally:
        sel.unregister(lsock)
        lsock.close()

        for key in sel.get_map().values():
            await close_connection(key.fileobj, key.data)

async def main(argv: Optional[list[str]] = None) -> int:
    """Parse command-line arguments and start the server."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(f"Usage: {sys.argv[0]} <host> <port>", file=sys.stderr)
        return 2

    try:
        port = int(args[1])
    except ValueError:
        print(f"Invalid port: {args[1]!r}", file=sys.stderr)
        return 2

    if not 0 <= port <= 65535:
        print(f"Invalid port: {port}; expected a value from 0 to 65535", file=sys.stderr)
        return 2

    await serve(args[0], port)
    return 0

asyncio.run(main(["192.168.0.3", "8000"]))