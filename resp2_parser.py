class Command_Parser:
    def __init__(self):
        self._buffer = b''

    def buffer_writer(self, data: bytes):
        self._buffer += data
        execution = self.handler(self._buffer)

        print("Execution: ", execution)
        return execution
    
    def handler(self, command: bytes):
        try:
            commands = []
            init = 0
            loop_size = command.find(b'\r\n', init)
            if command[:1] == b'*':
                init += loop_size + 2
                loop_size = int(command[1 : loop_size])

            for i in range(loop_size):
                header_trailing = command.find(b'\r\n', init)
                if header_trailing == -1:
                    return None  # Need more data
                header = int(command[init + 1 : header_trailing])

                init = header_trailing + 2
                end = init + header

                if len(command) < end + 2:
                    return None  # Need more data

                if command[end:end + 2] != b'\r\n':
                    raise ValueError("Invalid bulk string terminator")

                parsed_command = command[init:end]
                init = end + 2

                commands.append(parsed_command)

            return commands
        
        except Exception as e:
            print(e)
            return b'Error'

# def command_parser(command: bytes):
    
#     commands = []
#     try:
#         init = 0
#         loop_size = command.find(b'\r\n', init)
#         if command[:1] == b'*':
#             init += loop_size + 2
#             loop_size = int(command[1 : loop_size])

#         for i in range(loop_size):
#             header_trailing = command.find(b'\r\n', init)
#             if header_trailing == -1:
#                 return None  # Need more data
#             header = int(command[init + 1 : header_trailing])

#             init = header_trailing + 2
#             end = init + header

#             if len(command) < end + 2:
#                 return None  # Need more data

#             if command[end:end + 2] != b'\r\n':
#                 raise ValueError("Invalid bulk string terminator")

#             parsed_command = command[init:end]
#             init = end + 2

#             commands.append(parsed_command)

#         return commands
#     except Exception as e:
#         print(e)
#         return 0