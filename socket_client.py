import argparse
import socket
import sys
from typing import Optional, Sequence

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
DEFAULT_MESSAGE = "DEL name Chellappan"
DEFAULT_TIMEOUT = 5.0

def send_message(
    host: str,
    port: int,
    message: str,
    timeout: float = DEFAULT_TIMEOUT,
) -> bytes:
    """Send one UTF-8 message and return the complete echoed response."""
    payload = message.encode("utf-8")
    with socket.create_connection((host, port), timeout=timeout) as client:
        client.sendall(payload)

        response = bytearray()
        while len(response) < len(payload):
            chunk = client.recv(min(4096, len(payload) - len(response)))
            if not chunk:
                raise ConnectionError(
                    "The server closed the connection before sending the full response"
                )
            response.extend(chunk)

    return bytes(response)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?", default=DEFAULT_HOST)
    parser.add_argument("port", nargs="?", type=int, default=DEFAULT_PORT)
    parser.add_argument("message", nargs="?", default=DEFAULT_MESSAGE)
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"connection timeout in seconds (default: {DEFAULT_TIMEOUT:g})",
    )
    return parser

def main(argv: Optional[Sequence[str]] = None) -> int:
    """Parse arguments, send a message, and print the echoed response."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    if args.timeout <= 0:
        parser.error("timeout must be greater than zero")

    try:
        response = send_message(args.host, args.port, args.message, args.timeout)
    except (ConnectionError, OSError) as exc:
        print(f"Unable to communicate with {args.host}:{args.port}: {exc}", file=sys.stderr)
        return 1

    print(f"Received {response!r}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main([
    "192.168.1.43",
    "8000",
]))
