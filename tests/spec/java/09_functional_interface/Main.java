// 9.8 functional interfaces: inherited methods, Object methods and generic methods
import java.util.*;
import java.util.function.*;

@FunctionalInterface
interface Cmp<T> {
    int compare(T a, T b);
    boolean equals(Object o);
    default Cmp<T> reversed() { return (a, b) -> compare(b, a); }
}

interface X<T> { void run(List<T> l); }
interface Y<T> { void run(List<T> l); }
@FunctionalInterface
interface XY extends X<String>, Y<String> {}

@FunctionalInterface // ERROR two abstract methods
interface Two { void a(); void b(); }

@FunctionalInterface // ERROR no abstract method
interface None {}

@FunctionalInterface // ERROR not an interface
abstract class Cls { abstract void f(); }

interface GenericMethod { <T> T make(); }
interface Ret1 { Number get(); }
interface Ret2 { Integer get(); }
interface Ret extends Ret1, Ret2 {}

class Main {
    void f() {
        Cmp<String> c = (a, b) -> a.length() - b.length();
        c.reversed().compare("", "");
        XY xy = l -> l.get(0).length();
        Ret r = () -> 1;
        Integer i = r.get();
        Ret bad = () -> 1.5; // ERROR must return Integer
        GenericMethod g = () -> null; // ERROR lambda cannot implement a generic method
        Comparator<String> cs = c::compare;
        Object o = () -> {}; // ERROR Object is not functional
        Two t = () -> {}; // ERROR Two is not functional
    }
}
