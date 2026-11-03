class Set_Data_Type:
    def __init__(self):
        self.sets: dict[bytes, set[bytes]] = {}

    def sadd(self, key: bytes, members: list[bytes]) -> int:
        values = self.sets.setdefault(key, set())
        before = len(values)
        values.update(members)
        return len(values) - before

    def srem(self, key: bytes, members: list[bytes]) -> int:
        values = self.sets.get(key)
        if values is None:
            return 0
        removed = sum(member in values for member in members)
        values.difference_update(members)
        if not values:
            del self.sets[key]
        return removed

    def sismember(self, key: bytes, member: bytes) -> int:
        return int(member in self.sets.get(key, set()))

    def smembers(self, key: bytes) -> list[bytes]:
        return list(self.sets.get(key, set()))

    def scard(self, key: bytes) -> int:
        return len(self.sets.get(key, set()))
