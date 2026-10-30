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