import fnmatch

from persistence.aof import Append_Only_File
from . import context


def set_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        context.data.strings.strings(b"SET", commands[1], commands[2])
        if persist:
            Append_Only_File(commands)
        return b"+OK\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'set' command\r\n"


def get_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.strings(b"GET", commands[1])
        if result is None:
            return b"$-1\r\n"
        return (
            b"$" + str(len(result)).encode() + b"\r\n" + result + b"\r\n \n"
        )
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'get' command\r\n"


def del_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.strings(b"DEL", commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'del' command\r\n"


def expire_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.ttl_creator(commands[1], commands[2])
        result = result if isinstance(result, bytes) else str(result).encode()
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'expire' command\r\n"


def ttl_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.get_ttl(commands[1])
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'ttl' command\r\n"


def pttl_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.get_ttl_in_milliseconds(commands[1])
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'pttl' command\r\n"


def persist_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = context.data.strings.delete_ttl(commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'persist' command\r\n"


def exists_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = int(context.data.strings.exists(commands[1]))
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'exists' command\r\n"


def keys_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        keys = [
            key for key in context.data.strings.keys()
            if fnmatch.fnmatchcase(key, commands[1])
        ]
        response = [b"*" + str(len(keys)).encode() + b"\r\n"]
        response.extend(
            b"$" + str(len(key)).encode() + b"\r\n" + key + b"\r\n"
            for key in keys
        )
        return b"".join(response)
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'keys' command\r\n"


def scan_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        cursor = int(commands[1])
        if cursor != 0:
            return b"*2\r\n$1\r\n0\r\n*0\r\n"
        keys = context.data.strings.keys()
        if len(commands) > 2 and commands[2].upper() == b"MATCH":
            keys = [key for key in keys if fnmatch.fnmatchcase(key, commands[3])]
        if len(commands) > 4 and commands[4].upper() == b"COUNT":
            keys = keys[:max(0, int(commands[5]))]
        response = [
            b"*2\r\n$1\r\n0\r\n",
            b"*" + str(len(keys)).encode() + b"\r\n",
        ]
        response.extend(
            b"$" + str(len(key)).encode() + b"\r\n" + key + b"\r\n"
            for key in keys
        )
        return b"".join(response)
    except (IndexError, TypeError, ValueError):
        return b"-ERR syntax error\r\n"


def type_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = b"string" if context.data.strings.exists(commands[1]) else b"none"
        return b"+" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'type' command\r\n"


def dbsize_variable(commands: list[bytes], persist: bool = True) -> bytes:
    return b":" + str(context.data.strings.dbsize()).encode() + b"\r\n"


def flushdb_variable(commands: list[bytes], persist: bool = True) -> bytes:
    context.data.strings.flushdb()
    if persist:
        Append_Only_File(commands)
    return b"+OK\r\n"


def rename_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if not context.data.strings.rename(commands[1], commands[2]):
            return b"-ERR no such key\r\n"
        if persist:
            Append_Only_File(commands)
        return b"+OK\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'rename' command\r\n"


def randomkey_variable(commands: list[bytes], persist: bool = True) -> bytes:
    key = context.data.strings.randomkey()
    if key is None:
        return b"$-1\r\n"
    return b"$" + str(len(key)).encode() + b"\r\n" + key + b"\r\n"
