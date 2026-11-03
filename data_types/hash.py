class Hash_Data_Type:
    def __init__(self):
        self.hash: dict[bytes, dict[bytes, bytes]] = {}

    def hset(self, key: bytes, data: list[bytes]) -> int:
        # data: [field, value, field, value, ...]
        if not data or len(data) % 2 != 0:
            raise ValueError("HSET requires field-value pairs")

        if key not in self.hash:
            self.hash[key] = {}

        added = 0

        for i in range(0, len(data), 2):
            field = data[i]
            value = data[i + 1]

            if field not in self.hash[key]:
                added += 1

            self.hash[key][field] = value

        return added

    def hget(self, key: bytes, field: bytes) -> bytes | None:
        if key not in self.hash:
            return None

        return self.hash[key].get(field)

    def hmget(
        self,
        key: bytes,
        fields: list[bytes]
    ) -> list[bytes | None]:
        return [self.hget(key, field) for field in fields]

    def hgetall(self, key: bytes) -> list[bytes]:
        # Flat list for a RESP2 array: [field, value, ...]
        if key not in self.hash:
            return []

        result = []

        for field, value in self.hash[key].items():
            result.extend([field, value])

        return result

    def hexists(self, key: bytes, field: bytes) -> int:
        if key not in self.hash:
            return 0

        return int(field in self.hash[key])

    def hdel(self, key: bytes, fields: list[bytes]) -> int:
        if key not in self.hash:
            return 0

        deleted = 0

        for field in fields:
            if field in self.hash[key]:
                del self.hash[key][field]
                deleted += 1

        # Remove the key when its last field is deleted.
        if not self.hash[key]:
            del self.hash[key]

        return deleted

    def hlen(self, key: bytes) -> int:
        if key not in self.hash:
            return 0

        return len(self.hash[key])

    def hkeys(self, key: bytes) -> list[bytes]:
        if key not in self.hash:
            return []

        return list(self.hash[key].keys())

    def hvals(self, key: bytes) -> list[bytes]:
        if key not in self.hash:
            return []

        return list(self.hash[key].values())