# Freezing a value: module globals that other files receive.
L = [1, 2]
D = {"k": [1]}
T = ([], {})
NESTED = [{"a": []}]

def make():
    return [0]
