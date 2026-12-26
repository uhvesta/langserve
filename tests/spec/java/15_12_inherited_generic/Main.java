// 15.12.2 overload resolution through parameterized supertypes and bridge-like signatures
import java.util.*;

class Base<T> {
    String take(T t) { return ""; }
    int take(Integer i) { return 0; }
    <U extends T> U same(U u) { return u; }
}

class Str extends Base<String> {}
class Int extends Base<Integer> {} // ERROR two inherited methods get one signature

class Main {
    void f(Str s, Int i, List<Integer> li, Collection<Integer> ci) {
        var a = s.take("x");
          //^ type: String
        var b = s.take(1);
          //^ type: int
        i.take(1); // ERROR both signatures are identical
        var c = s.same("v");
          //^ type: String
        s.same(1); // ERROR Integer is not a String
        li.remove(0);
        var d = li.remove(0);
          //^ type: Integer
        var e = li.remove(Integer.valueOf(0));
          //^ type: boolean
        var g = ci.remove(0);
          //^ type: boolean
    }
}
