// 15.28 switch expression result types, yield and control flow restrictions
import java.util.*;

class Main {
    void f(int n) {
        var a = switch (n) { case 0 -> 1; default -> 2.0; };
          //^ type: double
        var b = switch (n) { case 0 -> "x"; default -> { yield "y"; } };
          //^ type: String
        List<String> c = switch (n) { case 0 -> new ArrayList<>(); default -> List.of(); };
        Runnable r = switch (n) { case 0 -> () -> {}; default -> null; };
        long d = switch (n) { case 0: yield 1; default: yield 'c'; };
        byte e = switch (n) { case 0 -> 1; default -> 2; };
        int g = switch (n) { case 0 -> 1; default -> "s"; }; // ERROR String result
        int h = switch (n) { case 0 -> {} default -> 1; }; // ERROR block completes without a value
        var i = switch (n) { default -> throw new RuntimeException(); }; // ERROR no result expression
        int j = switch (n) { case 0 -> 1; }; // ERROR not exhaustive
        for (;;) {
            int k = switch (n) {
                case 0 -> { break; } // ERROR cannot break out of a switch expression
                default -> 1;
            };
            break;
        }
    }

    int g(int n) {
        return switch (n) {
            case 0 -> { return 1; } // ERROR cannot return out of a switch expression
            default -> 1;
        };
    }

    void h(int n) {
        int yield = 1;
        yield = 2;
        yield(); // ERROR bare call of yield
        this.yield();
    }

    void yield() {}
}
