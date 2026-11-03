def bulk_response(value: bytes | None) -> bytes:
    if value is None:
        return b"$-1\r\n"
    return b"$" + str(len(value)).encode() + b"\r\n" + value + b"\r\n"


def array_response(values: list[bytes | None]) -> bytes:
    response = [b"*" + str(len(values)).encode() + b"\r\n"]
    response.extend(bulk_response(value) for value in values)
    return b"".join(response)
