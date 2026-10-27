import time

class Strings:
    def __init__(self):
        self._strings: dict[bytes, bytes] = {}

    def get_variable(self, variable: bytes) -> bytes | None:
        return self._strings.get(variable)

    def get_variables(self) -> dict[bytes, bytes]:
        return self._strings.copy()

    def strings(
        self,
        modifier: bytes,
        variable: bytes,
        value: bytes | None = None
    ):
        if modifier == b'GET':
            return self.get_variable(variable)

        if modifier == b'SET':
            self._strings[variable] = value
            return 1

        if modifier == b'DEL':
            return 1 if self._strings.pop(variable, None) is not None else 0

        return 0


class Time_To_Live(Strings):
    def __init__(self):
        super().__init__()
        self._destruct_strings: dict[bytes, float] = {}

    def _expire_if_needed(self, variable: bytes) -> None:
        expires_at = self._destruct_strings.get(variable)

        if expires_at is not None and time.monotonic() >= expires_at:
            self._destruct_strings.pop(variable, None)
            self._strings.pop(variable, None)

    def get_variable(self, variable: bytes) -> bytes | None:
        self._expire_if_needed(variable)
        return super().get_variable(variable)

    def get_variables(self) -> dict[bytes, bytes]:
        for variable in tuple(self._destruct_strings):
            self._expire_if_needed(variable)
        return super().get_variables()

    def strings(
        self,
        modifier: bytes,
        variable: bytes,
        value: bytes | None = None
    ):
        self._expire_if_needed(variable)
        result = super().strings(modifier, variable, value)

        if modifier in (b'SET', b'DEL'):
            self._destruct_strings.pop(variable, None)

        return result

    def ttl_handler(self, variable: bytes):
        self._expire_if_needed(variable)

    def ttl_creator(self, variable: bytes, ttl: bytes):
        if self.get_variable(variable) is None:
            return 0

        self._destruct_strings[variable] = time.monotonic() + int(ttl)

        return 1


def main():
    storage = Time_To_Live()
    variable = b"example"

    assert storage.strings(b"SET", variable, b"value") == 1
    assert storage.get_variable(variable) == b"value"
    assert storage.ttl_creator(variable, b"1000") == 1

    print("Stored variables:", storage.get_variables())
    print("Lazy TTL started for:", variable)


if __name__ == "__main__":
    main()
