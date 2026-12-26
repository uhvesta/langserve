// 14.11.1 dominance of case labels
class Main {
    void f(Object o) {
        switch (o) {
            case Integer i when i > 0 -> {}
            case Integer i -> {}
            case Number n -> {}
            case CharSequence cs -> {}
            case String s -> {} // ERROR dominated by CharSequence
            default -> {}
        }
        switch (o) {
            case Number n -> {}
            case Integer i -> {} // ERROR dominated by Number
            default -> {}
        }
        switch (o) {
            case String s -> {}
            case String s when s.isEmpty() -> {} // ERROR dominated by the unguarded one
            default -> {}
        }
        switch (o) {
            case String s when s.isEmpty() -> {}
            case String s when s.length() > 1 -> {}
            case String s -> {}
            case Object x -> {}
        }
    }

    void g(Integer n) {
        switch (n) {
            case 1, 2 -> {}
            case Integer i when i > 10 -> {}
            case Integer i -> {}
        }
        switch (n) {
            case Integer i -> {}
            case 3 -> {} // ERROR dominated by the type pattern
        }
    }

    void h(Object o) {
        switch (o) {
            case Object x -> {}
            default -> {} // ERROR unconditional pattern and default
        }
        switch (o) {
            case String s -> {}
        } // ERROR not exhaustive
        switch (o) {
            case null -> {}
            default -> {}
        }
        switch (o) {
            case String s -> {}
            case null, default -> {}
        }
    }
}
