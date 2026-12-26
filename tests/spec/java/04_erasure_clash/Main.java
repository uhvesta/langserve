// 4.6 and 8.4.8.3 erasure: two methods with the same erasure cannot both be declared
import java.util.*;

interface Visitor<T> { void visit(T t); }

class Main {
    void a(List<String> l) {}
    void a(List<Integer> l) {} // ERROR same erasure
    void b(List<String> l) {}
    void b(Set<String> l) {}
    <T> void c(T t) {}
    void c(Object o) {} // ERROR clashes with erased T
    <T extends Number> void d(T t) {}
    void d(Object o) {}
    <T extends Comparable<T>> void e(T t) {}
    void e(Object o) {}
    void f(int[] a) {}
    void f(Integer[] a) {}
}

class Parent<T> {
    void put(T t) {}
}

class Child extends Parent<String> {
    void put(Object o) {} // ERROR clashes with erasure of put(T) without overriding
}

class Good extends Parent<String> {
    @Override void put(String s) {}
}

class Both implements Visitor<String>, Comparable<Both> {
    public void visit(String s) {}
    public int compareTo(Both o) { return 0; }
}
