// 8.1.1.2 sealed classes: permits and the modifiers of direct subclasses
sealed class Shape permits Circle, Square, Tri {}
final class Circle extends Shape {}
non-sealed class Square extends Shape {}
class Tri extends Shape {} // ERROR needs sealed, non-sealed or final
class Extra extends Shape {} // ERROR not listed in permits
class Sub extends Square {}

sealed interface Op permits Plus, Minus, Listed {}
record Plus() implements Op {}
enum Minus implements Op { M }
interface Listed extends Op {} // ERROR sealed interface child needs a modifier

sealed interface Implicit {}
final class One implements Implicit {}

class Plain {}
non-sealed class Odd extends Plain {} // ERROR non-sealed without sealed parent

sealed class Lonely {} // ERROR no subclasses

sealed class Wrong permits Stranger {} // ERROR listed class does not extend it
final class Stranger {}

class Main {
    void f() {
        new Square() {};
        Implicit i = new One();
        Implicit j = new Implicit() {}; // ERROR anonymous class cannot implement sealed
        class Loc implements Implicit {} // ERROR local class cannot implement sealed
    }
}
