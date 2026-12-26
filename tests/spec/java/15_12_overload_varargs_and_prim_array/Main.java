import java.util.Arrays;
import java.util.function.ToIntFunction;

class Main {
    static void check(boolean b, String msg, Object... args) {}
    static void check(boolean b, String msg, Object arg) {}

    static class Foo {
        int tag;
        int tag() { return tag; }
    }

    <T> void f(T value) {
        check(true, "x", value);
      //^ def: 6
        byte[] copy = Arrays.copyOf(new byte[1], 2);
                           //^ type: byte[]
        ToIntFunction<Foo> fn = Foo::tag;
                                   //^ def: 10
    }
}
