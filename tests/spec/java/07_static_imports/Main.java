// 7.5.3 and 7.5.4 single and on-demand static imports, and their shadowing
import static s.Child.of;
import static s.Child.size;
import static s.Lib.Nested;
import static s.Lib.Twin;
import static s.Lib.instance; // ERROR not static
import static java.util.Arrays.*;
import static java.lang.Integer.*;

class Main {
    void f() {
        String a = of(1);
                 //^ def: s/Lib.java:6
        String b = of("x");
                 //^ def: s/Lib.java:7
        int n = size;
              //^ def: s/Lib.java:5
        Nested x = new Nested();
        int t = Twin;
        String u = Twin();
        sort(new int[0]);
        int m = MAX_VALUE;
        String h = toString(5); // ERROR Object.toString is found first
        int p = parseInt("1");
        hidden = 1; // ERROR not imported
    }

    static class Own {
        static String of() { return ""; }
        void g() {
            of();
            of(1); // ERROR member method of shadows the import
        }
    }

    void g() {
        int size = 0;
        size++;
        var l = asList(1, 2);
          //^ type: List<Integer>
    }
}
