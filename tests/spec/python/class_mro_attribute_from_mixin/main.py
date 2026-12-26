# datamodel 3.3.2: attribute lookup walks the whole MRO
class Loud:
    volume: int = 9

    def shout(self) -> str:
        return self.speak().upper()  # ERROR unknown on mixin

    def level(self) -> int:
        return self.volume


class Dog(Loud):
    def speak(self) -> str:
        return "woof"


Dog().shout().lower()
