# Database Commands

This change adds keyspace inspection and database-management commands to Mini
Redis. They operate on the single in-memory database currently provided by
[`storage.py`](./storage.py).

## Added commands

| Command | Behavior |
| --- | --- |
| `EXISTS key` | Returns `1` when the key exists, otherwise `0`. |
| `KEYS pattern` | Returns all keys matching a glob pattern such as `user:*`. |
| `SCAN cursor` | Returns a cursor and a batch of keys. Cursor `0` is supported; a non-zero cursor returns an empty final batch. |
| `SCAN cursor MATCH pattern COUNT count` | Filters and limits a scan result. |
| `TYPE key` | Returns `string` for an existing key and `none` for a missing key. |
| `DBSIZE` | Returns the number of live keys. Expired keys are removed before counting. |
| `FLUSHDB` | Removes every key and all expiration metadata. |
| `RENAME old new` | Moves a value to a new key and preserves its remaining expiration. |
| `RANDOMKEY` | Returns a random key or a null bulk response when the database is empty. |

## Implementation details

- Database operations are exposed by the storage layer and dispatched through
  [`commands.py`](./commands.py).
- Expired keys are cleaned before keyspace operations inspect the database.
- `RENAME` replaces an existing destination key and transfers the source key's
  expiration.
- `FLUSHDB` and successful `RENAME` operations are written to the append-only
  file so they can be replayed during startup recovery.
- Read-only inspection commands do not modify the dataset or the AOF.

## Scope

The implementation supports one logical database and string values only. The
`SCAN` implementation supports cursor `0` and returns one complete snapshot
batch; it is intentionally simpler than Redis's incremental cursor algorithm.
