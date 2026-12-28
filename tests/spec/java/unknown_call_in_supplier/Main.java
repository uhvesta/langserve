// 18.5.1: a lambda whose result is not known says nothing of the type it is inferred for
import static lib.missing.Mocks.mock;

import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Main {
    static class Reg {}

    static void f() {
        List<Reg> a = Stream.generate(() -> mock(Reg.class)).limit(10).toList();
        List<Reg> b = Stream.generate(() -> mock(Reg.class)).toList();
        Optional<Reg> c = Optional.of(1).map(x -> mock(Reg.class)).filter(x -> true);
    }
}
