// 8.4.2, 8.4.8.3, 9.4.1.3: same-erasure-no-override name clashes across classes and interfaces
import java.util.List;

interface A {
    void f(List<String> ls);
}

interface B {
    void f(List<Integer> ls);
}

interface C extends A, B {} // ERROR name clash

abstract class D implements A, B {} // ERROR name clash

interface E extends A {
    void f(List<Integer> ls); // ERROR name clash
}

interface GenA<T> {
    void g(List<T> ls);
}

interface SubOk extends GenA<String> {
    @Override
    void g(List<String> ls);
}

interface RawOk extends A {
    @SuppressWarnings("rawtypes")
    void f(List ls);
}
