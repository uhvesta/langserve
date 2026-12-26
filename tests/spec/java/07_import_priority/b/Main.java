// 7.5 import priority: single-type over same package over on-demand
package b;

import a.List;
import java.util.*;

class Main {
    void f() {
        List l = new List();
        int x = l.fromA;
                //^ def: a/List.java:5
        Date d = new Date();
        int y = d.fromB;
                //^ def: b/Date.java:5
        long t = d.getTime(); // ERROR package Date beats java.util.Date on demand
        Map<String, List> m = new HashMap<>();
        java.util.List<List> real = new ArrayList<>();
        real.add(l);
    }
}
