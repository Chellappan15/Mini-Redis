from storage import Time_To_Live
from persistence.aof import Append_Only_File

data = None
def initialize_storage():
    global data
    data = Time_To_Live()

def ping() -> bytes:
    return b"+PONG\r\n"

def set_variable(commands: list[bytes]) -> bytes:
    try:
        data.strings(b"SET", commands[1], commands[2])
        Append_Only_File(commands)
        return b"+OK\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'set' command\r\n"

def get_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.strings(b"GET", commands[1])

        if result is None:
            return b"$-1\r\n"
        Append_Only_File(commands)
        return b"$" + str(len(result)).encode() + b"\r\n" + result + b"\r\n \n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'get' command\r\n"

def del_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.strings(b"DEL", commands[1])
        Append_Only_File(commands)
        return b":" + str(result).encode() + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'del' command\r\n"

def expire_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.ttl_creator(commands[1], commands[2])
        result = result if isinstance(result, bytes) else str(result).encode()
        Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError, ValueError):
        return b"-ERR wrong number of arguments for 'expire' command\r\n"

def ttl_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.get_ttl(commands[1])
        Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'ttl' command\r\n"

def pttl_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.get_ttl_in_milliseconds(commands[1])
        Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'pttl' command\r\n"

def persist_variable(commands: list[bytes]) -> bytes:
    try:
        result = data.delete_ttl(commands[1])
        Append_Only_File(commands)
        return b":" + result + b"\r\n"
    except (IndexError, TypeError):
        return b"-ERR wrong number of arguments for 'persist' command\r\n"

def execute_commands(data: list[bytes] | str):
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
    }

    handler = possible_commands.get(command)

    if handler is None:
        return b"-ERR unknown command\r\n"

    result = handler(data) if command != b"PING" else handler()

    print(result)
    return result