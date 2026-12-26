// 7.5 single-type import of a member class, and obscuring of package names
import p.Outer.Inner;
import p.Outer.*;
import p.Outer;


class Main {
    void f(Outer o) {
        Inner i = o.new Inner();
        int v = i.v;
        Sn s = new Sn();
        Cb cb = () -> {};
        new Inner(); // ERROR no enclosing instance
        Outer.Inner j = i;
        p.Outer q = o;
    }
}
