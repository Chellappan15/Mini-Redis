import random
import time


class Strings:
    def __init__(self):
        self._strings: dict[bytes, bytes] = {}

    def get_variable(self, variable: bytes) -> bytes | None:
        return self._strings.get(variable)

    def get_variables(self) -> dict[bytes, bytes]:
        return self._strings.copy()

    def exists(self, variable: bytes) -> bool:
        return self.get_variable(variable) is not None

    def keys(self) -> list[bytes]:
        return list(self.get_variables())

    def dbsize(self) -> int:
        return len(self.get_variables())

    def flushdb(self) -> None:
        self._strings.clear()

    def rename(self, old: bytes, new: bytes) -> bool:
        if old == new:
            return self.exists(old)
        value = self.get_variable(old)
        if value is None:
            return False
        self._strings[new] = value
        del self._strings[old]
        return True

    def randomkey(self) -> bytes | None:
        variables = self.keys()
        return random.choice(variables) if variables else None

    def strings(
        self,
        modifier: bytes,
        variable: bytes,
        value: bytes | None = None
    ):
        if modifier == b"GET":
            return self.get_variable(variable)

        if modifier == b"SET":
            if value is None:
                return b"-ERR missing value\r\n"

            self._strings[variable] = value
            return 1

        if modifier == b"DEL":
            return 1 if self._strings.pop(variable, None) is not None else 0

        return 0


class Time_To_Live(Strings):
    def __init__(self):
        super().__init__()
        self._destruct_strings: dict[bytes, float] = {}

    def _clear_ttl(self, variable: bytes) -> None:
        self._destruct_strings.pop(variable, None)

    def _expire_if_needed(self, variable: bytes) -> None:
        expires_at = self._destruct_strings.get(variable)

        if expires_at is not None and time.monotonic() >= expires_at:
            self._clear_ttl(variable)
            self._strings.pop(variable, None)

    def get_variable(self, variable: bytes) -> bytes | None:
        self._expire_if_needed(variable)
        return super().get_variable(variable)

    def get_variables(self) -> dict[bytes, bytes]:
        for variable in tuple(self._destruct_strings):
            self._expire_if_needed(variable)

        return super().get_variables()

    def flushdb(self) -> None:
        super().flushdb()
        self._destruct_strings.clear()

    def rename(self, old: bytes, new: bytes) -> bool:
        self._expire_if_needed(old)
        self._expire_if_needed(new)
        value = self.get_variable(old)
        if value is None:
            return False

        self._strings[new] = value
        if old in self._destruct_strings:
            self._destruct_strings[new] = self._destruct_strings[old]
        else:
            self._clear_ttl(new)
        del self._strings[old]
        self._clear_ttl(old)
        return True

    def strings(
        self,
        modifier: bytes,
        variable: bytes,
        value: bytes | None = None
    ):
        self._expire_if_needed(variable)

        if modifier == b"SET":
            self._clear_ttl(variable)

        result = super().strings(modifier, variable, value)

        if modifier == b"DEL":
            self._clear_ttl(variable)

        return result

    def get_ttl(self, variable: bytes) -> bytes:
        self._expire_if_needed(variable)

        if variable not in self._strings:
            return b"-2"

        expires_at = self._destruct_strings.get(variable)

        if expires_at is None:
            return b"-1"

        remaining = max(0, int(expires_at - time.monotonic()))

        if remaining == 0:
            self._expire_if_needed(variable)
            return b"-2"

        return str(remaining).encode()

    def get_ttl_in_milliseconds(self, variable: bytes) -> bytes:
        self._expire_if_needed(variable)

        if variable not in self._strings:
            return b"-2"

        expires_at = self._destruct_strings.get(variable)

        if expires_at is None:
            return b"-1"

        remaining = max(
            0,
            int((expires_at - time.monotonic()) * 1000)
        )

        if remaining == 0:
            self._expire_if_needed(variable)
            return b"-2"

        return str(remaining).encode()

    def delete_ttl(self, variable: bytes) -> bytes:
        self._expire_if_needed(variable)

        if variable not in self._strings:
            return b"-2"

        if variable not in self._destruct_strings:
            return b"-1"

        self._clear_ttl(variable)
        return b"1"

    def ttl_creator(self, variable: bytes, ttl: bytes):
        self._expire_if_needed(variable)

        if variable not in self._strings:
            return b"-2"

        try:
            ttl_seconds = int(ttl)
        except ValueError:
            return b"-ERR invalid expire time\r\n"

        if ttl_seconds <= 0:
            self.strings(b"DEL", variable)
            return 1

        self._destruct_strings[variable] = (
            time.monotonic() + ttl_seconds
        )

        return 1
