// 18.5.2: a generic call without arguments takes its type from the overload it is passed to
import java.lang.reflect.*;
import java.util.function.*;

class Main {
    interface Call<E extends Executable, T> { T apply(E e, Supplier<T> s); }

    <T> T invoke(Constructor<T> c, Object outer, Function<String, String> f, Call<Constructor<T>, T> call) { return null; }
    Object invoke(Method m, Object target, String s, Call<Method, Object> call) { return null; }

    static <E extends Executable, T> Call<E, T> pass() { return (e, s) -> s.get(); }

    <T> T make(Constructor<T> c, Object outer) {
        return invoke(c, outer, x -> x, pass());
    }
    Object run(Method m, Object o) {
        return invoke(m, o, "", pass());
    }
}
