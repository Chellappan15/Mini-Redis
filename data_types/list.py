from collections import deque


class List_Data_Type:
    def __init__(self):
        self.lists: dict[bytes, deque[bytes]] = {}

    def _get(self, key: bytes) -> deque[bytes]:
        return self.lists.setdefault(key, deque())

    def lpush(self, key: bytes, values: list[bytes]) -> int:
        items = self._get(key)
        for value in values:
            items.appendleft(value)
        return len(items)

    def rpush(self, key: bytes, values: list[bytes]) -> int:
        items = self._get(key)
        items.extend(values)
        return len(items)

    def lpop(self, key: bytes, count: int = 1) -> list[bytes]:
        items = self.lists.get(key)
        if not items:
            return []
        result = [items.popleft() for _ in range(min(count, len(items)))]
        if not items:
            del self.lists[key]
        return result

    def rpop(self, key: bytes, count: int = 1) -> list[bytes]:
        items = self.lists.get(key)
        if not items:
            return []
        result = [items.pop() for _ in range(min(count, len(items)))]
        if not items:
            del self.lists[key]
        return result

    def lrange(self, key: bytes, start: int, stop: int) -> list[bytes]:
        items = list(self.lists.get(key, ()))
        if stop < 0:
            stop = len(items) + stop
        if start < 0:
            start = len(items) + start
        if start < 0:
            start = 0
        if stop < start or start >= len(items):
            return []
        return items[start:stop + 1]

    def llen(self, key: bytes) -> int:
        return len(self.lists.get(key, ()))
