// 14.18, 14.19 and 14.10 throw, synchronized and assert operand types
class Main {
    void f(int n, Integer boxed, Exception ex) throws Exception {
        synchronized (this) {}
        synchronized (boxed) {}
        synchronized (new int[0]) {}
        synchronized (n) {} // ERROR primitive lock
        assert n > 0;
        assert n > 0 : "bad " + n;
        assert boxed != null : n;
        assert n : "x"; // ERROR condition is not boolean
        assert true : f2(); // ERROR void detail
        if (boxed > 0) throw null;
        if (boxed < 0) throw ex;
        if (n == 3) throw "s"; // ERROR String is not throwable
        Boolean flag = true;
        if (flag) {}
        while (boxed) {} // ERROR Integer is not boolean
    }

    void f2() {}

    void g(int n) {
        n + 1; // ERROR not a statement
    }
}
