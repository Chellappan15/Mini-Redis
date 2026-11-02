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

[`commands.py`](./commands.py) maps command names to handlers. Handlers operate
on the shared storage instance and return Redis-style RESP2 responses.

Command execution has a persistence switch. Client commands use the default
behavior and are written to the AOF. Commands replayed during startup recovery
disable persistence, preventing recovered commands from being appended to the
same file again.

### Storage and expiration

[`storage.py`](./storage.py) stores byte strings in memory. `Time_To_Live`
extends the basic string store with expiration timestamps. Expiration is
checked when a key is accessed rather than by a background deletion thread.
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
- Only string values are supported.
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
commands.py               Command handlers and dispatch
storage.py                In-memory strings and TTL management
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