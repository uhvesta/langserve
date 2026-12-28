// 8.8.7: other statements may come before super(..), but it stands at the top level of the body
class Main {
    Main(String s, int n) { }
    static class C extends Main {
        C(int k) {
            if (k > 0) {
                super("c", k); // ERROR
            }
        }
    }
    static class D extends Main {
        D(int k) {
            int twice = 2 * k;
            super("d", twice);
        }
    }
}
