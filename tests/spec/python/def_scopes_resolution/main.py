# executionmodel 4.2 name resolution: definitions picked by the nearest enclosing scope
name = "global"


def outer() -> None:
    name = "outer"

    class C:
        name = "class"

        def m(self) -> None:
            print(name)
                 #^ def: 6

    def reads_global() -> None:
        global name
        print(name)
             #^ def: 2

    print(C, reads_global, name)
