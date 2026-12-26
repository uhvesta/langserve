// 14.11.1 guard expressions may not use or assign changing variables
class Main {
    void f(Object o) {
        int reassigned = 0;
        reassigned = 1;
        switch (o) {
            case Integer i when i > reassigned -> {} // ERROR not effectively final
            default -> {}
        }
        int later = 0;
        switch (o) {
            case Integer i when i > later -> {} // ERROR later is assigned below
            default -> {}
        }
        later++;
        switch (o) {
            case Character c when (c = 'a') > 0 -> {} // ERROR binding assigned in guard
            default -> {}
        }
        switch (o) {
            case Character c -> { c = 'b'; }
            default -> {}
        }
    }
}
