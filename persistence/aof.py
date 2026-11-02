import os

def Append_Only_File(command: bytes | list[bytes]):
    try:
        with open("aof.txt", "a") as f:
            command = " ".join(
                item.decode("utf-8") for item in command
            )

            f.write(command + "\n")
            f.flush()
            os.fsync(f.fileno())

            print("Data safely written to disk.")

    except Exception as e:
        print(e)

def compaction(storage: dict):
    try:
        commands = ""
        for data in storage.items():
            print(data[0])
            commands += f"SET {data[0].decode("utf-8")} {data[1].decode("utf-8")}\n"

        with open("aof.txt", "w") as f:
            f.write(commands)
            f.flush()
            os.fsync(f.fileno())

            print("Compaction done successfully")
    except Exception as e:
        print(e)