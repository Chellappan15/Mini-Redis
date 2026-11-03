from persistence.aof import Append_Only_File
from . import context
from .response import array_response, bulk_response


def list_push_handler(commands: list[bytes], persist: bool, right: bool) -> bytes:
    try:
        if len(commands) < 3:
            raise ValueError
        method = context.data.lists.rpush if right else context.data.lists.lpush
        result = method(commands[1], commands[2:])
        if persist:
            Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError, ValueError):
        command = "rpush" if right else "lpush"
        return f"-ERR wrong number of arguments for '{command}' command\r\n".encode()


def lpush_handler(commands: list[bytes], persist: bool = True) -> bytes:
    return list_push_handler(commands, persist, right=False)


def rpush_handler(commands: list[bytes], persist: bool = True) -> bytes:
    return list_push_handler(commands, persist, right=True)


def list_pop_handler(commands: list[bytes], persist: bool, right: bool) -> bytes:
    try:
        count = int(commands[2]) if len(commands) > 2 else 1
        if count < 0:
            raise ValueError
        method = context.data.lists.rpop if right else context.data.lists.lpop
        values = method(commands[1], count)
        if persist and values:
            Append_Only_File(commands)
        if len(commands) > 2:
            return array_response(values)
        return bulk_response(values[0] if values else None)
    except (IndexError, TypeError, ValueError):
        command = "rpop" if right else "lpop"
        return f"-ERR wrong number of arguments for '{command}' command\r\n".encode()


def lpop_handler(commands: list[bytes], persist: bool = True) -> bytes:
    return list_pop_handler(commands, persist, right=False)


def rpop_handler(commands: list[bytes], persist: bool = True) -> bytes:
    return list_pop_handler(commands, persist, right=True)


def lrange_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        values = context.data.lists.lrange(commands[1], int(commands[2]), int(commands[3]))
        return array_response(values)
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'lrange' command\r\n"


def llen_handler(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        return b":" + str(context.data.lists.llen(commands[1])).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'llen' command\r\n"
