from resp2_parser import Command_Parser
from commands import execute_commands, initialize_storage
import asyncio
from persistence.recovery import recover_data

async def handle_client(reader, writer):
    try:
        parser = Command_Parser()
        data = b""

        while True:
            buffer = await reader.readline()

            if not buffer:
                print("Done")
                break

            data += buffer
            print(f"Received: {data}")
            user_command = parser.buffer_writer(buffer)

            if isinstance(user_command, list):
                result = execute_commands(user_command)
                print("Command executed successfully.")
                writer.write(result)
                await writer.drain()

    except Exception as e:
        print("Socket: ", e)

    finally:
        writer.close()
        await writer.wait_closed()

async def main():
    server = await asyncio.start_server(
        handle_client, '192.168.0.7', 8001)

    addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
    print(f'Serving on {addrs}')

    async with server:
        initialize_storage()
        recover_data()

        await server.serve_forever()

asyncio.run(main())