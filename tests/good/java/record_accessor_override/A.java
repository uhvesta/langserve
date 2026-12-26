class A {
    void f() {
        record Local(int i) {
            @Override public int i() { return 1; }
        }
        record Two(String s) {
            @Override @SuppressWarnings("x") public String s() { return "a"; }
        }
    }
}
