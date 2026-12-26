// 15.29 constant expressions drive narrowing, switch labels and reachability
class Main {
    static final String PRE = "a";
    static final int N = 3;
    static final Integer BOXED = 4;
    static final int FROM_CALL = Math.abs(1);

    void f(String s, int i) {
        final String local = PRE + N;
        switch (s) {
            case PRE -> {}
            case local -> {}
            case PRE + "b" + (1 + 2) -> {}
            default -> {}
        }
        switch (i) {
            case N * 2 -> {}
            case N > 2 ? 1 : 0 -> {}
            case (int) 9L -> {}
            case BOXED -> {} // ERROR boxed type is not a constant
            case FROM_CALL -> {} // ERROR method call is not a constant
            default -> {}
        }
        byte a = N + 1;
        byte b = BOXED; // ERROR not a constant
        char c = N > 2 ? 'x' : 'y';
        short d = (short) 70000;
        byte e = (N << 6) - 100;
        byte g = N << 6; // ERROR 192
    }

    void g() {
        final boolean on = 1 < 2 && !false;
        while (on) {}
        ; // ERROR unreachable
    }
}
