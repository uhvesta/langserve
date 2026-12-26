// 4.8 raw types: members are erased, including unrelated generic methods' returns
import java.util.*;

class Box<T> {
    T value;
    List<String> names = new ArrayList<>();
    static List<String> shared = new ArrayList<>();
    T get() { return value; }
    void set(T t) { value = t; }
    <U> U pick(U u) { return u; }
}

class Main {
    public static void main(String[] args) {
        Box raw = new Box<Integer>();
        raw.set("anything");
        Object o = raw.get();
        Integer i = raw.get(); // ERROR erased to Object
        String s = raw.names.get(0); // ERROR instance member of raw type is raw
        String t = Box.shared.get(0);
        String u = raw.pick("x"); // ERROR generic method is erased too
        Box<String> unchecked = raw;
        String v = unchecked.get();
        List rl = new ArrayList<String>();
        rl.add(1);
        for (String x : rl) {} // ERROR element is Object
        for (Object x : rl) {}
        List<Integer> li = rl;
        Map m = new HashMap<String, Integer>();
        for (Map.Entry<String, Integer> e : m.entrySet()) {} // ERROR raw entrySet yields Object
        Set keys = m.keySet();
        Box<?> wild = raw;
        wild.set(null);
        wild.set("no"); // ERROR capture
    }
}
