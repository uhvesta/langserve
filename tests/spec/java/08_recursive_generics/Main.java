// 8.1.2 recursive bounds: the self type pattern and builder chains
class Main {
    abstract static class Builder<B extends Builder<B>> {
        String name;
        @SuppressWarnings("unchecked")
        B self() { return (B) this; }
        B name(String n) { name = n; return self(); }
    }

    static final class Car extends Builder<Car> {
        int wheels;
        Car wheels(int n) { wheels = n; return this; }
    }

    static class Open<B extends Open<B>> extends Builder<B> {}

    void f() {
        Car c = new Car().name("a").wheels(4);
        var w = new Open<>().name("x");
        Open<?> o = new Open<>();
        var n = o.name("y");
        n.name("z").self();
        Builder<Car> b = c;
        Car d = b.self();
        Builder<?> any = c;
        any.name("q").wheels(1); // ERROR the capture is only a Builder
        new Builder<String>() {}; // ERROR String is not a Builder
        new Car().name(1); // ERROR int is not a String
    }

    static <E extends Enum<E>> E first(Class<E> c) { return c.getEnumConstants()[0]; }
    enum K { X }
    void g() {
        K k = first(K.class);
        first(String.class); // ERROR String is not an enum
    }
}
