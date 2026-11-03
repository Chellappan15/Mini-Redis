from persistence.aof import Append_Only_File
from . import context
from .response import array_response, bulk_response


def hashset_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        added_keys = context.data.hash.hset(commands[1], commands[2:])
        if persist:
            Append_Only_File(commands)
        return b":" + str(added_keys).encode() + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'hset' command\r\n"


def hashget_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return bulk_response(context.data.hash.hget(commands[1], commands[2]))
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hget' command\r\n"


def hashmget_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if len(commands) < 3:
            raise ValueError
        return array_response(context.data.hash.hmget(commands[1], commands[2:]))
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'hmget' command\r\n"


def hashgetall_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return array_response(context.data.hash.hgetall(commands[1]))
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hgetall' command\r\n"


def hashexists_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return b":" + str(context.data.hash.hexists(commands[1], commands[2])).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hexists' command\r\n"


def hashdel_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if len(commands) < 3:
            raise ValueError
        deleted = context.data.hash.hdel(commands[1], commands[2:])
        if persist and deleted:
            Append_Only_File(commands)
        return b":" + str(deleted).encode() + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'hdel' command\r\n"


def hashlen_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return b":" + str(context.data.hash.hlen(commands[1])).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hlen' command\r\n"


def hashkeys_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return array_response(context.data.hash.hkeys(commands[1]))
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hkeys' command\r\n"


def hashvals_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return array_response(context.data.hash.hvals(commands[1]))
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'hvals' command\r\n"
