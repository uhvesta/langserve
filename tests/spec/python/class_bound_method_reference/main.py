# datamodel 3.2 instance methods: a bound method drops the first parameter
from typing import Callable


class Greeter:
    def greet(self, who: str) -> str:
        return "hi " + who


bound: Callable[[str], str] = Greeter().greet
unbound: Callable[[Greeter, str], str] = Greeter.greet
wrong: Callable[[str], str] = Greeter.greet  # ERROR unbound needs self
