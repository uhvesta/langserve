// 6.4.1 a member or local type shadows single-type and on-demand imports and java.lang
import java.util.List;
import java.util.*;

class Main {
    static class List<T> {
        T only;
    }

    static class Integer {}

    void m() {
        List<String> l = new List<>();
      //^ def: 6
        String s = l.only;
        l.add("x"); // ERROR our List has no add
        java.util.List<String> u = new ArrayList<>();
        u.add("y");
        Integer i = 5; // ERROR our Integer
        java.lang.Integer j = 5;
        Object o = new Integer();
        class ArrayList {
            int mine;
        }
        int k = new ArrayList().mine;
        new ArrayList().add(1); // ERROR local class has no add
        var set = new HashSet<java.lang.Integer>();
        set.add(j);
        set.add(i); // ERROR our Integer is not java.lang.Integer
    }
}
