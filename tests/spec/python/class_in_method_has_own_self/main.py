"""The methods of a class inside of a method belong to that class, whatever was asked of the outer one first."""


class Case:
    def setup(self):
        self.count = 1

    def total(self):
        return self.count
        #           ^ type: int

    def run(self):
        before = self.count

        class Stream:
            def __init__(self, data):
                self.data = data.encode()
                self.length = len(self.data)
                #             ^ type: int
                self.index = 0

            def __len__(self):
                return self.length
                #      ^ type: parameter self: Self

            def tell(self):
                return self.index
                #           ^ type: int

            def seek(self, offset):
                self.index = self.length + offset
                #                 ^ type: int
                #    ^ type: int
                print(self.missing)  # ERROR no attribute missing

        return Stream("a").tell() + self.count + before


print(Case().run())
