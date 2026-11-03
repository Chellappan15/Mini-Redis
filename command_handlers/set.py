from persistence.aof import Append_Only_File
from . import context
from .response import array_response


def set_add_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if len(commands) < 3:
            raise ValueError
        result = context.data.sets.sadd(commands[1], commands[2:])
        if persist:
            Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'sadd' command\r\n"


def set_remove_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if len(commands) < 3:
            raise ValueError
        result = context.data.sets.srem(commands[1], commands[2:])
        if persist and result:
            Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'srem' command\r\n"


def set_is_member_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return b":" + str(context.data.sets.sismember(commands[1], commands[2])).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'sismember' command\r\n"


def set_members_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return array_response(context.data.sets.smembers(commands[1]))
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'smembers' command\r\n"


def set_cardinality_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return b":" + str(context.data.sets.scard(commands[1])).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'scard' command\r\n"
