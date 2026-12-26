# narrowing: a member lookup follows the narrowed type
class Cat:
    def sound(self) -> str:
        return "m"


class Dog:
    def sound(self) -> str:
        return "w"


def f(p: Cat | Dog) -> None:
    if isinstance(p, Cat):
        p.sound()
         #^ def: 3
    else:
        p.sound()
         #^ def: 8
