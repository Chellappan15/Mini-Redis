from storage import Time_To_Live
from persistence.aof import Append_Only_File, compaction
import fnmatch

data = None
def initialize_storage():
    global data
    data = Time_To_Live()

def compaction_handler():
    compaction(data._strings)

def ping() -> bytes:
    compaction_handler()
    return b"+PONG\r\n"

def set_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        data.strings(b"SET", commands[1], commands[2])
        if persist:
            Append_Only_File(commands)
        return b"+OK\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'set' command\r\n"

def get_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.strings(b"GET", commands[1])

        if result is None:
            return b"$-1\r\n"
        if persist:
            Append_Only_File(commands)
        return b"$" + str(len(result)).encode() + b"\r\n" + result + b"\r\n \n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'get' command\r\n"

def del_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.strings(b"DEL", commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'del' command\r\n"

def expire_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.ttl_creator(commands[1], commands[2])
        result = result if isinstance(result, bytes) else str(result).encode()
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'expire' command\r\n"

def ttl_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.get_ttl(commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'ttl' command\r\n"

def pttl_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.get_ttl_in_milliseconds(commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'pttl' command\r\n"

def persist_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = data.delete_ttl(commands[1])
        if persist:
            Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'persist' command\r\n"

def exists_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        result = int(data.exists(commands[1]))
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'exists' command\r\n"

def keys_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        pattern = commands[1]
        keys = [
            key for key in data.keys()
            if fnmatch.fnmatchcase(key, pattern)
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

        keys = data.keys()
        if len(commands) > 2 and commands[2].upper() == b"MATCH":
            pattern = commands[3]
            keys = [
                key for key in keys
                if fnmatch.fnmatchcase(key, pattern)
            ]
        if len(commands) > 4 and commands[4].upper() == b"COUNT":
            count = max(0, int(commands[5]))
            keys = keys[:count]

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
        result = b"string" if data.exists(commands[1]) else b"none"
        return b"+" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'type' command\r\n"

def dbsize_variable(commands: list[bytes], persist: bool = True) -> bytes:
    return b":" + str(data.dbsize()).encode() + b"\r\n"

def flushdb_variable(commands: list[bytes], persist: bool = True) -> bytes:
    data.flushdb()
    if persist:
        Append_Only_File(commands)
    return b"+OK\r\n"

def rename_variable(commands: list[bytes], persist: bool = True) -> bytes:
    try:
        if not data.rename(commands[1], commands[2]):
            return b"-ERR no such key\r\n"
        if persist:
            Append_Only_File(commands)
        return b"+OK\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'rename' command\r\n"

def randomkey_variable(commands: list[bytes], persist: bool = True) -> bytes:
    key = data.randomkey()
    if key is None:
        return b"$-1\r\n"
    return b"$" + str(len(key)).encode() + b"\r\n" + key + b"\r\n"

def execute_commands(data: list[bytes] | str, persist: bool = True):
    if not data:
        return b"-ERR empty command\r\n"

    if isinstance(data, str):
        data = [command.encode() for command in data.split(" ")]

    command = data[0].upper()

    possible_commands = {
        b"PING": ping,
        b"SET": set_variable,
        b"DEL": del_variable,
        b"GET": get_variable,
        b"EXPIRE": expire_variable,
        b"TTL": ttl_variable,
        b"PTTL": pttl_variable,
        b"PERSIST": persist_variable,
        b"EXISTS": exists_variable,
        b"KEYS": keys_variable,
        b"SCAN": scan_variable,
        b"TYPE": type_variable,
        b"DBSIZE": dbsize_variable,
        b"FLUSHDB": flushdb_variable,
        b"RENAME": rename_variable,
        b"RANDOMKEY": randomkey_variable,
    }

    handler = possible_commands.get(command)

    if handler is None:
        return b"-ERR unknown command\r\n"

    result = handler(data, persist) if command != b"PING" else handler()

    print(result)
    return result