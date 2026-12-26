// 4.4 type variables: a bound that is a type variable, members of the bound, static context use
import java.util.*;

class Node<E extends Comparable<E>, L extends List<E>> {
    L items;
    E first;

    <S extends E> void add(S s) {
        items.add(s);
        first = s;
        int c = s.compareTo(first);
    }

    static E shared; // ERROR class type variable in static field

    static void helper() {
        E local = null; // ERROR class type variable in static method
    }

    static <E> E id(E e) { return e; }

    void mix(E e) {
        String s = Node.<String>id("a");
        E back = id(e);
        Object o = e;
        e.compareTo(back);
        e.length(); // ERROR Comparable has no length
    }

    class Inner {
        E value = first;
        L copy() { return items; }
    }

    static class Nested {
        E value; // ERROR nested static class cannot see E
    }
}

class Main {
    static <T, U extends T> T widen(U u) {
        T t = u;
        U bad = t; // ERROR T is not U
        return t;
    }

    public static void main(String[] args) {
        var n = new Node<Integer, ArrayList<Integer>>();
        n.items = new ArrayList<>();
        n.add(1);
        ArrayList<Integer> l = n.items;
        new Node<String, List<Integer>>(); // ERROR List<Integer> is not a List<String>
        new Node<Object, List<Object>>(); // ERROR Object is not Comparable
    }
}
