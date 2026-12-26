// 15.28.1 every path of a switch expression yields a value or completes abruptly
class Main {
    void f(int n) {
        int h = switch (n) { case 0 -> {} default -> 1; }; // ERROR block completes without a value
        int j = switch (n) { case 0 -> 1; }; // ERROR not exhaustive
        int k = switch (n) {
            case 0 -> { while (true) {} }
            case 1 -> { if (n > 0) yield 1; else throw new RuntimeException(); }
            default -> { yield 2; }
        };
        int m = switch (n) {
            case 0:
                System.out.println();
            case 1:
                yield 1;
            default:
                yield 2;
        };
    }
}
