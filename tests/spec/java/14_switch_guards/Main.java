// 14.11 when guards: boolean, effectively final captures, constant false guard
class Main {
    void f(Object o, int limit) {
        int reassigned = 0;
        reassigned = 1;
        int once = 2;
        switch (o) {
            case Integer i when i > limit && i > once -> {}
            case Integer i when i > reassigned -> {} // ERROR guard uses a non effectively final local
            case String s when s -> {} // ERROR guard is not boolean
            case Long l when false -> {} // ERROR guard is constant false
            case Double d when d > 0 && once > 0 -> {}
            default -> {}
        }
        switch (o) {
            case Character c when (c = 'a') > 0 -> {} // ERROR binding assigned in guard
            default -> {}
        }
        switch (o) {
            case Integer i when true -> {}
            case String s -> {}
            default -> {}
        }
    }

    boolean positive;

    void g(Object o) {
        switch (o) {
            case Integer i when positive -> { i++; }
            default -> positive = false;
        }
    }
}
