// 8.1.4 superclass rules: final, interface as superclass, cycles through member types
final class Leaf {}
class A extends Leaf {} // ERROR cannot extend final
interface I {}
class B extends I {} // ERROR interface as superclass
class C implements Leaf {} // ERROR class as superinterface
class D extends E {} // ERROR cyclic inheritance
class E extends D {}
class F implements I, I {} // ERROR repeated interface
class G extends Enum<G> {} // ERROR cannot extend Enum directly
record R(int a) {}
class H extends R {} // ERROR records are final
class J extends Object implements I {}
class K extends J implements I {}
class Outer<T> {
    class In {}
    static class Self extends Outer<Self> {}
    class Deep extends Outer<T>.In {}
}
class L extends Outer<String>.In {
    L(Outer<String> o) {
        o.super();
    }
}
class M extends Outer<String>.In {
    M() {} // ERROR needs an enclosing instance
}
