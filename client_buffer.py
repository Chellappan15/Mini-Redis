class Client_Buffer:
    """Accumulate and extract complete RESP2 responses from client reads."""

    def __init__(self):
        self._buffer = b""

    def buffer_writer(self, data: bytes):
        self._buffer += data
        response = self.handler(self._buffer)

        if response is not None:
            self._buffer = self._buffer[response[1]:]
            return response[0]

        return None

    def handler(self, response: bytes):
        if len(response) < 2:
            return None

        response_type = response[:1]
        if response_type in (b"+", b"-", b":"):
            end = response.find(b"\r\n")
            if end == -1:
                return None
            end += 2
            return response[:end], end

        if response_type == b"$":
            header_end = response.find(b"\r\n")
            if header_end == -1:
                return None

            try:
                length = int(response[1:header_end])
            except ValueError:
                raise ValueError("Invalid RESP bulk string length") from None

            if length == -1:
                end = header_end + 2
                return response[:end], end

            end = header_end + 2 + length + 2
            if len(response) < end:
                return None
            if response[end - 2:end] != b"\r\n":
                raise ValueError("Invalid RESP bulk string terminator")

            return response[:end], end

        raise ValueError("Unsupported RESP response type")
