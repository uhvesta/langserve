// 7.5.2 on-demand ambiguity is reported at the use, not at the import
import p.*;
import q.*;
import java.util.*;
import java.awt.*;

class Main {
    void f() {
        int k = Only.n;
        Object a = new p.Item();
        Object b = new q.Item();
        Item i = null; // ERROR ambiguous between p and q
        List<String> l = null; // ERROR ambiguous between java.util and java.awt
        ArrayList<String> ok = null;
        Point pt = null;
    }
}
