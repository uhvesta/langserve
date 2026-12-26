# annotations string annotations: forward and nested class references
class Outer:
    class Inner:
        def parent(self) -> "Outer":
            return Outer()

    def child(self) -> "Outer.Inner":
        return self.Inner()

    def missing(self) -> "Inner2":  # ERROR undefined name in annotation
        return 1


Outer().child().parent().child().parent()
Outer().child().child()  # ERROR Inner has no child
