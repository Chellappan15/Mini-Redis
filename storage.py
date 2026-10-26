class Strings:
    def __init__(self):
        self._strings = {}

    def strings(self, modifier: str, variable: str, value: str = None):
        if modifier == 'GET':
            return self._strings.get(variable, 0)

        if modifier == 'SET':
            self._strings[variable] = value
            return 1

        if modifier == 'DEL':
            return 1 if self._strings.pop(variable, None) is not None else 0

        return 0