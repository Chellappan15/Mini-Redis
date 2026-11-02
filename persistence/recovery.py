from commands import execute_commands

def recover_data():
    try:
        with open("aof.txt", "r") as f:
            data = f.read()
            if not data:
                print("Recovery complete")
                return
            data = data.split("\n")

            for command in data:
                if command.strip():
                    execute_commands(command, persist=False)

            print("Recovery complete")
            # return 1

    except Exception as e:
        print("Recovery failed: ", e)
        # return 0