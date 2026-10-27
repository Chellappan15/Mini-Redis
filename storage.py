class Strings:
    def __init__(self):
        self._strings: dict[bytes, bytes] = {}

    def strings(
        self,
        modifier: bytes,
        variable: bytes,
        value: bytes | None = None
    ):
        if modifier == b'GET':
            return self._strings.get(variable, None)

        if modifier == b'SET':
            self._strings[variable] = value
            return 1

        if modifier == b'DEL':
            return 1 if self._strings.pop(variable, None) is not None else 0

        return 0