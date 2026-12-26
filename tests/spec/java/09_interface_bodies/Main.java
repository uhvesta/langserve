// 9.4 which interface methods need a body and which may not have one
interface Wrong {
    default void a(); // ERROR default needs a body
    void b() {} // ERROR abstract method with a body
    static void c(); // ERROR static needs a body
    private void d(); // ERROR private needs a body
    default void fine() {}
}
