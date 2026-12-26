// 14.11.1.1 non-exhaustive switches over sealed types, records, enums and boxed values
class Main {
    sealed interface S permits A, B {}
    record A() implements S {}
    record B() implements S {}
    record Pair(S left, S right) {}
    static sealed class C permits D {}
    static final class D extends C {}
    enum E { X, Y }

    int holey(Pair p) {
        return switch (p) { // ERROR Pair(B, B) is missing
            case Pair(A a, S s) -> 1;
            case Pair(B a, A b) -> 2;
        };
    }

    int partial(S s) {
        return switch (s) { // ERROR B is missing
            case A a -> 1;
        };
    }

    int concreteSealed(C c) {
        return switch (c) { // ERROR C itself is concrete
            case D d -> 1;
        };
    }

    int en(E e) {
        return switch (e) { // ERROR Y is missing
            case X -> 1;
        };
    }

    void statements(Object o, E e, S s, Boolean b, Integer n) {
        switch (o) { // ERROR not exhaustive
            case String str -> {}
        }
        switch (e) {
            case X -> {}
        }
        switch (e) { // ERROR case null makes it need exhaustiveness
            case null -> {}
            case X -> {}
        }
        switch (s) { // ERROR pattern switch must be exhaustive
            case A a -> {}
        }
        switch (n) {
            case 1 -> {}
        }
        switch (s) { // ERROR a guarded pattern covers nothing
            case A a when a != null -> {}
            case B x -> {}
        }
    }
}
