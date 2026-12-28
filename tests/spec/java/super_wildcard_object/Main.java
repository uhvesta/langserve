// 4.10.2: `? super Object` is captured as a variable between Object and Object
import java.util.*;

class Main {
    static Collection<? super Object> friends() { return null; }
    static void f() {
        Collection<Object> c = friends();
        Collection<? super Number> n = null;
        Collection<Number> m = n; // ERROR a super type of Number need not be Number
    }
}
