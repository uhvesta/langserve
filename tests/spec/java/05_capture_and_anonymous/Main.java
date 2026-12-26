import java.util.function.Function;

class Main {
    static class Base {
        Base(int n) {}
    }

    <F, T> T run(Function<F, ? extends T> fn, F x) {
        Base b = new Base(1) {};
                   //^ def: 4
        var r = fn.apply(x);
          //^ type: T
        return r;
    }
}
