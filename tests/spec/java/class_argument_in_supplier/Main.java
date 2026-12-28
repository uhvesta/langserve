// 18.5.1: a call with a class literal inside a lambda gives the lambda's result type
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Main {
    static class Reg {}
    static <T> T mock(Class<T> c) { return null; }
    @SafeVarargs static <T> T mock(T... reified) { return null; }

    static void f() {
        List<Reg> r = Stream.generate(() -> mock(Reg.class)).limit(10).toList();
        var v = Stream.generate(() -> mock(Reg.class));
          //^ type: Stream<Reg>
    }
}
