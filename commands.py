from storage import Storage
from command_handlers import context
from command_handlers.hash import (
    hashdel_handler,
    hashget_handler,
    hashgetall_handler,
    hashkeys_handler,
    hashlen_handler,
    hashmget_handler,
    hashset_handler,
    hashvals_handler,
    hashexists_handler,
)
from command_handlers.list import (
    llen_handler,
    lpop_handler,
    lpush_handler,
    lrange_handler,
    rpop_handler,
    rpush_handler,
)
from command_handlers.set import (
    set_add_handler,
    set_cardinality_handler,
    set_is_member_handler,
    set_members_handler,
    set_remove_handler,
)
from command_handlers.string import (
    dbsize_variable,
    del_variable,
    exists_variable,
    expire_variable,
    flushdb_variable,
    get_variable,
    keys_variable,
    pttl_variable,
    persist_variable,
    randomkey_variable,
    rename_variable,
    scan_variable,
    set_variable,
    ttl_variable,
    type_variable,
)


def initialize_storage():
    context.set_data(Storage())


def ping() -> bytes:
    return b"+PONG\r\n"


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
        b"HSET": hashset_handler,
        b"HGET": hashget_handler,
        b"HMGET": hashmget_handler,
        b"HGETALL": hashgetall_handler,
        b"HEXISTS": hashexists_handler,
        b"HDEL": hashdel_handler,
        b"HLEN": hashlen_handler,
        b"HKEYS": hashkeys_handler,
        b"HVALS": hashvals_handler,
        b"LPUSH": lpush_handler,
        b"RPUSH": rpush_handler,
        b"LPOP": lpop_handler,
        b"RPOP": rpop_handler,
        b"LRANGE": lrange_handler,
        b"LLEN": llen_handler,
        b"SADD": set_add_handler,
        b"SREM": set_remove_handler,
        b"SISMEMBER": set_is_member_handler,
        b"SMEMBERS": set_members_handler,
        b"SCARD": set_cardinality_handler,
    }

    handler = possible_commands.get(command)
    if handler is None:
        return b"-ERR unknown command\r\n"

    result = handler(data, persist) if command != b"PING" else handler()
    print(result)
    return result
