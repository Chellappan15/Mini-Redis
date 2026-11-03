# Mini Redis

Mini Redis is a small, educational Redis-compatible server written in Python. It
implements a focused subset of Redis commands over a TCP connection and is
designed to demonstrate how a networked key-value store works internally.

The project keeps the active dataset in memory, parses Redis Serialization
Protocol (RESP2) requests, executes commands against a simple storage layer,
and persists commands in an append-only file (AOF). When the server starts, it
replays the AOF to rebuild the in-memory dataset.

## What the project demonstrates

- Asynchronous TCP networking with Python's `asyncio`
- RESP2 command parsing, including arrays and bulk strings
- Command dispatch and Redis-style response values
- In-memory string storage using byte keys and values
- Key expiration with seconds and millisecond TTL queries
- Append-only persistence with an explicit recovery mode
- Separation between networking, parsing, command execution, storage, and
  persistence

## Supported commands

| Command | Description |
| --- | --- |
| `PING` | Returns a server health response |
| `SET key value` | Stores a string value |
| `GET key` | Reads a string value |
| `DEL key` | Deletes a key |
| `EXPIRE key seconds` | Sets a key expiration time |
| `TTL key` | Returns the remaining lifetime in seconds |
| `PTTL key` | Returns the remaining lifetime in milliseconds |
| `PERSIST key` | Removes the expiration from a key |
| `EXISTS key` | Checks whether a key exists |
| `KEYS pattern` | Returns keys matching a glob pattern |
| `SCAN cursor [MATCH pattern] [COUNT count]` | Iterates through keys |
| `TYPE key` | Returns the type of a key |
| `DBSIZE` | Returns the number of keys |
| `FLUSHDB` | Deletes all keys in the database |
| `RENAME old new` | Renames a key |
| `RANDOMKEY` | Returns a random key |
| `HSET key field value [field value ...]` | Sets one or more hash fields |
| `HGET key field` | Reads a hash field |
| `HMGET key field [field ...]` | Reads multiple hash fields |
| `HGETALL key` | Returns all hash fields and values |
| `HEXISTS key field` | Checks whether a hash field exists |
| `HDEL key field [field ...]` | Deletes hash fields |
| `HLEN key` | Returns the number of fields in a hash |
| `HKEYS key` | Returns all fields in a hash |
| `HVALS key` | Returns all values in a hash |
| `LPUSH key value [value ...]` | Adds values to the left side of a list |
| `RPUSH key value [value ...]` | Adds values to the right side of a list |
| `LPOP key [count]` | Removes values from the left side of a list |
| `RPOP key [count]` | Removes values from the right side of a list |
| `LRANGE key start stop` | Returns a range of list values |
| `LLEN key` | Returns the length of a list |
| `SADD key member [member ...]` | Adds members to a set |
| `SREM key member [member ...]` | Removes members from a set |
| `SISMEMBER key member` | Checks whether a member belongs to a set |
| `SMEMBERS key` | Returns all set members |
| `SCARD key` | Returns the cardinality of a set |

Commands and responses use bytes internally so that the server can preserve
the wire-level RESP2 representation.

## Architecture

### Server

[`server.py`](./server.py) starts an asynchronous TCP server, accepts client
connections, reads request data, and sends command responses. Storage is
initialized and recovery is completed before the server begins serving
requests.

### Protocol parsing

[`resp2_parser.py`](./resp2_parser.py) incrementally parses RESP2 arrays and
bulk strings. It retains incomplete input until the rest of a command arrives,
which allows requests to be received across multiple network reads.

### Command execution

[`commands.py`](./commands.py) provides the public command dispatcher.
Data-type-specific handlers live under [`command_handlers/`](./command_handlers/):
string/keyspace, hash, list, and set handlers are separated into their own
modules. Handlers operate on the shared storage instance and return Redis-style
RESP2 responses.

Command execution has a persistence switch. Client commands use the default
behavior and are written to the AOF. Commands replayed during startup recovery
disable persistence, preventing recovered commands from being appended to the
same file again.

### Storage and expiration

[`storage.py`](./storage.py) coordinates the data-type implementations. Strings
and TTL management are implemented in [`data_types/string.py`](./data_types/string.py).
`Time_To_Live` extends the basic string store with expiration timestamps.
Lists, sets, and hashes are implemented in their respective modules under
[`data_types/`](./data_types/). Expiration is checked when a key is accessed
rather than by a background deletion thread.
This keeps the implementation simple while preserving the expected lazy
expiration behavior.

### Persistence and recovery

[`persistence/aof.py`](./persistence/aof.py) records commands as newline-
separated text in `aof.txt`. [`persistence/recovery.py`](./persistence/recovery.py)
reads the file at startup and replays each command without rewriting it.

The AOF is intentionally simple and is meant for learning purposes. It is not
a production-grade Redis AOF format and does not provide replication,
transactions, snapshots, authentication, or crash-recovery guarantees beyond
each flushed command.

## Current scope and limitations

Mini Redis is intentionally smaller than Redis itself:

- The dataset is process-local and held entirely in memory.
- Hashes, lists, and sets are supported in addition to strings.
- There is no authentication, authorization, TLS, replication, or clustering.
- The server currently uses a fixed bind address and port in `server.py`.
- The AOF stores plain-text commands and grows indefinitely.
- Concurrent clients share the same in-memory dataset.
- RESP2 support is limited to the request forms implemented by the parser.

These limitations make the code easier to study and provide clear areas for
future development, such as configurable networking, more data types,
improved protocol validation, AOF compaction, and automated integration tests.

## Project layout

```text
server.py                 Async TCP server
commands.py               Public command dispatcher
command_handlers/string.py String and keyspace command handlers
command_handlers/hash.py  Hash command handlers
command_handlers/list.py  List command handlers
command_handlers/set.py   Set command handlers
storage.py                Data-type storage coordinator
data_types/string.py      Strings and TTL management
data_types/hash.py        Hash data type
data_types/list.py        List data type
data_types/set.py         Set data type
resp2_parser.py           RESP2 request parser
persistence/aof.py        Append-only file writer
persistence/recovery.py   Startup replay logic
aof.txt                   Local append-only command log
tests/                    Unit tests
```

## Status

This is a learning project and an experimental miniature Redis
implementation. Its focus is clarity of implementation rather than complete
Redis compatibility or production deployment.