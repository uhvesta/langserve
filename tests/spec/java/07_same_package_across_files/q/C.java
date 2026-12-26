// 7.3 a file of another package sees only public types
package q;

import p.A;
import p.B; // ERROR B is not public

public class C {
    A a = new A();
    void f() {
        a.make(); // ERROR make is package private
        int n = A.count; // ERROR count is package private
    }
}
