// 8.1.1.1 abstract classes: which members must be implemented and by whom
import java.util.*;

abstract class Shape<T> implements Comparable<T> {
    abstract double area();
    abstract void accept(T t);
    public String toString() { return "" + area(); }
}

abstract class Mid extends Shape<String> {
    double area() { return 0; }
    public abstract int hashCode();
}

class Done extends Mid {
    void accept(String s) {}
    public int compareTo(String s) { return 0; }
    public int hashCode() { return 1; }
}

class Missing extends Mid { // ERROR hashCode, accept and compareTo are not implemented
}

class Wrong extends Shape<Integer> { // ERROR accept(Integer) is not implemented
    double area() { return 1; }
    void accept(Object o) {} // ERROR clashes with accept(T) after erasure
    public int compareTo(Integer o) { return 0; }
}

class Concrete { // ERROR not abstract yet has an abstract method
    abstract void f();
}

abstract class Bad {
    private abstract void p(); // ERROR private abstract
    static abstract void s(); // ERROR static abstract
    final abstract void q(); // ERROR final abstract
}

class Main {
    void f() {
        new Mid(); // ERROR abstract
        new Mid() {
            void accept(String s) {}
            public int compareTo(String s) { return 1; }
            public int hashCode() { return 2; }
        };
        new Mid[3].clone();
        var list = new AbstractList<String>() {
            public String get(int i) { return ""; }
            public int size() { return 0; }
        };
        list.stream();
    }
}
