class Client_Buffer:
    """Accumulate and extract complete RESP2 responses from client reads."""

    def __init__(self):
        self._buffer = b""

    def buffer_writer(self, data: bytes):
        """
        Append data and return one complete raw RESP2 response.

        Returns None when more data is needed.
        Call with b"" to extract another response already buffered.
        """
        self._buffer += data
        print(data)
        result = self.handler(self._buffer)

        if result is None:
            return None

        response, consumed = result
        self._buffer = self._buffer[consumed:]
        return response

    def handler(self, response: bytes):
        """Return (raw_response, bytes_consumed), or None if incomplete."""
        if not response:
            return None

        response_type = response[:1]

        # Simple strings, errors, and integers.
        if response_type in (b"+", b"-", b":"):
            header_end = response.find(b"\r\n")
            if header_end == -1:
                return None

            if response_type == b":":
                self._parse_integer(
                    response[1:header_end],
                    "Invalid RESP integer",
                )

            end = header_end + 2
            return response[:end], end

        # Bulk strings.
        if response_type == b"$":
            header_end = response.find(b"\r\n")
            if header_end == -1:
                return None

            length = self._parse_integer(
                response[1:header_end],
                "Invalid RESP bulk string length",
            )

            if length < -1:
                raise ValueError("Invalid RESP bulk string length")

            body_start = header_end + 2

            if length == -1:
                return response[:body_start], body_start

            body_end = body_start + length
            end = body_end + 2

            if len(response) < end:
                return None

            if response[body_end:end] != b"\r\n":
                raise ValueError("Invalid RESP bulk string terminator")

            return response[:end], end

        # Arrays, including nested arrays.
        if response_type == b"*":
            header_end = response.find(b"\r\n")
            if header_end == -1:
                return None

            count = self._parse_integer(
                response[1:header_end],
                "Invalid RESP array length",
            )

            if count < -1:
                raise ValueError("Invalid RESP array length")

            position = header_end + 2

            if count == -1:
                return response[:position], position

            for _ in range(count):
                result = self.handler(response[position:])
                if result is None:
                    return None

                _, consumed = result
                position += consumed

            return response[:position], position

        raise ValueError("Unsupported RESP response type")

    @staticmethod
    def _parse_integer(value: bytes, error_message: str):
        """Parse an optional sign followed by ASCII decimal digits."""
        digits = value[1:] if value[:1] in (b"+", b"-") else value

        if not digits or not all(48 <= byte <= 57 for byte in digits):
            raise ValueError(error_message)

        try:
            return int(value)
        except ValueError:
            raise ValueError(error_message) from None