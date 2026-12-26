// 14.11 selector types and constant labels for enum, boxed and string selectors
class Main {
    enum E { A, B }

    void f(E e, long l, Long boxed, boolean b, Object o, Character c) {
        switch (e) {
            case A -> {}
            case C -> {} // ERROR no such constant
            default -> {}
        }
        switch (e) {
            case E.A -> {}
            case E.B -> {}
        }
        switch (o) {
            case E.A -> {}
            case 1 -> {} // ERROR int constant for an Object selector
            default -> {}
        }
        switch (c) {
            case 'x' -> {}
            case "y" -> {} // ERROR String label
            default -> {}
        }
        switch (e) {
            case 0 -> {} // ERROR int label for an enum
            default -> {}
        }
    }
}
