class A {
    static <T extends RuntimeException> T as(Throwable t) { throw new RuntimeException(t); }
    static void f(Exception e) { final Object o = as(e); }
}
