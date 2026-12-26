// 4.9 intersection types: members of every bound are visible, order of bounds sets the erasure
import java.util.*;
import java.io.*;

interface Named { String name(); }
interface Sized { int size(); default boolean empty() { return size() == 0; } }

class Base implements Serializable { int id; void touch() {} }

class Item extends Base implements Named, Sized, Comparable<Item> {
    public String name() { return "i"; }
    public int size() { return 1; }
    public int compareTo(Item o) { return id - o.id; }
}

class Main {
    static <T extends Base & Named & Sized> String describe(T t) {
        t.touch();
        var n = t.name();
          //^ type: String
        var s = t.size() + t.id;
          //^ type: int
        boolean e = t.empty();
        Base b = t;
        Named m = t;
        Serializable z = t;
        return n + s + e + b + m + z;
    }

    static <T extends Object & Comparable<? super T>> T max(List<? extends T> list) {
        T best = list.get(0);
        for (T t : list) if (t.compareTo(best) > 0) best = t;
        return best;
    }

    public static void main(String[] args) {
        var item = new Item();
        String d = describe(item);
        Item top = max(List.of(item, new Item()));
        describe(new Base()); // ERROR Base is not Named
        max(List.of(new Object())); // ERROR Object is not Comparable
        Sized s = () -> 3;
        describe(s); // ERROR Sized alone does not satisfy Base
        var x = (Named & Sized) item;
        x.name();
        x.size();
        x.touch(); // ERROR touch is not in the intersection
    }
}
