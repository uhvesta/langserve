class Main {
    Main(Runnable r) { }

    Main() {
        this(() -> {
            class Local { void g() { } }
            new Local().g();
        });
    }

    class Inner { }

    Main(int a) {
        this(() -> {
            new Inner(); // ERROR no-enclosing-instance
        });
    }
}
