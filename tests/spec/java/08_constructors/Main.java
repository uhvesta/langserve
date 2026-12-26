// 8.8 constructors: implicit super calls, default constructors and explicit invocations
class Base {
    Base(int x) {}
}

class NoCtor extends Base {} // ERROR default constructor has no matching super

class Implicit extends Base {
    Implicit() {} // ERROR implicit super() does not apply
}

class Chained extends Base {
    int v;
    static int s;
    Chained() {
        this(s);
    }
    Chained(int a) {
        super(a);
    }
    Chained(String a) {
        this(a.length() + v); // ERROR instance field before constructor call
    }
    Chained(char c) {
        super(hash()); // ERROR instance method before superclass constructor
    }
    Chained(long l) {
        super(Chained.stat());
    }
    int hash() { return 1; }
    static int stat() { return 2; }
}

class Loop {
    Loop() { this(1); }
    Loop(int i) { this(); } // ERROR recursive constructor invocation
}

class Named {
    void Named() {}
    Named(String... parts) {}
}

class Kid extends Named {
    Kid() {}
}

class Main {
    void f() {
        new Named().Named();
        new Named("a", "b");
        new Base(); // ERROR no such constructor
        new Loop(2);
    }
}
