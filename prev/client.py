import argparse
import socket
import sys
from typing import Optional, Sequence

def send_message(
    host: str,
    port: int,
    message: bytes,
    timeout: float = DEFAULT_TIMEOUT,
) -> bytes:
    with socket.create_connection((host, port), timeout=timeout) as client:
        client.settimeout(timeout)
        client.sendall(message)

        response = bytearray()
        while True:
            chunk = client.recv(4096)
            if not chunk:
                break

            response.extend(chunk)

            # Temporary: simple strings and errors end with CRLF.
            if response.endswith(b"\r\n"):
                break

    return bytes(response)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?", default=DEFAULT_HOST)
    parser.add_argument("port", nargs="?", type=int, default=DEFAULT_PORT)
    parser.add_argument("message", nargs="?", default=SET)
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

# if __name__ == "__main__":
#     raise SystemExit(main([
#     "192.168.0.4",
#     "8001",
# ]))