# `self.x = ..` in a function inside of a method declares nothing where the method itself does.
import time


class Test:
    def run(self):
        def loop():
            self.seen = time.time()
#                ^ def: 11

        self.seen = None
        loop()
        print(self.seen)
#                  ^ def: 11


class OnlyInside:
    def run(self):
        def loop():
            self.late = 1

        loop()
        return self.late
#                   ^ def: 20
