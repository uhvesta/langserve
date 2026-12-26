// 15.25 multi-interface intersection LUB, lambda body with generic type arguments, nested class visibility
import java.util.*;
import java.util.stream.*;

interface I1 { void a(); }
interface I2 { void b(); }
class C1 implements I1, I2 { public void a() {} public void b() {} }
class C2 implements I1, I2 { public void a() {} public void b() {} }

class Box<A, B> {
    static <X> Stream<X> of(X x) { return Stream.of(x); }
}

class Main {
    void take1(I1 x) {}
    void take2(I2 x) {}

    void test(boolean flag, C1 c1, C2 c2) {
        take1(flag ? c1 : c2);
        take2(flag ? c1 : c2);
        List<String> list = List.of("a", "b");
        long n = list.stream()
            .flatMap(path ->
                Stream.<Box<String, Integer>>of(new Box<>())
                    .map(b -> path.length()))
            .count();
    }
}
