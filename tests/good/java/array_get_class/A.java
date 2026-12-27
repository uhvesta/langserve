class A {
    static <T> T from(String s, Class<T> c) { return null; }
    static void f() {
        String[] e = {"a", null};
        String[] t = from("x", e.getClass());
        Class<? extends String[]> c = e.getClass();
    }
}
