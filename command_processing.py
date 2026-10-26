from storage import Strings

data = None
def initialize_storage():
    global data
    data = Strings()

def ping():
    return "PONG"

def set_variable(commands: list[str]):
    try:
        return data.strings("SET", commands[1], commands[2])
    except Exception as e:
        print(e)

def get_variable(commands: list[str]):
    try:
        return data.strings(commands, commands[1], commands[2])
    except Exception as e:
        print(e)

def del_variable(commands: list[str]):
    try:
        return data.strings(commands[0], commands[1], commands[2])
    except Exception as e:
        print(e)

def command_parser(data: bytes):
    command = data.decode("utf-8").strip()
    split_command = command.split(" ")
    print(command)

    possible_commands = {
        "PING": ping,
        "SET": set_variable,
        "DEL": del_variable,
        "GET": get_variable
    }

    handler = possible_commands.get(split_command[0])

    if handler is None:
        return "ERR unknown command"

    result = handler(split_command)
    print(result)

    return result
