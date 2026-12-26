// 6.6, 8.1, 8.4.8.4, 9.4.1.3, 14.11, 15.8.2, 15.8.4: extends/implements access, T.class/T.Inner, A.this/A.super, switch default labels, covariant diamond, private vs interface
package p;

import java.util.LinkedList;
import java.util.List;
import java.util.Queue;
import other.PkgPriv; // ERROR package-private class

class BadExtPkg extends PkgPriv {} // ERROR package access

class OuterPriv {
    private static class Secret {}
    private interface SecretIface {}
    class Allowed extends Secret {}
}

class BadExtPriv extends OuterPriv.Secret {} // ERROR private access
class BadImplPriv implements OuterPriv.SecretIface {} // ERROR private access

class Holder {
    static class Inner {}
}

class TypeVarSelect<T extends Holder> {
    Class<?> bad1() { return T.class; } // ERROR cannot select from a type variable
    Class<?> bad2() { return T[].class; } // ERROR cannot select from a type variable
    void ok(T.Inner x) {}
}

class EnclA {}
class EnclB {
    void bad() {
        Object o = EnclA.this; // ERROR not an enclosing class
        int h = EnclA.super.hashCode(); // ERROR not an enclosing class
    }
}

class SwitchLabels {
    int okNullDefault(Object o) {
        return switch (o) {
            case String s -> s.length();
            case null, default -> 0;
        };
    }
}

interface I1<E> { List<E> m(); }
interface I2<E> { Queue<E> m(); }
interface I3<E> { LinkedList<E> m(); }
interface GoodDiamond<E> extends I1<E>, I2<E>, I3<E> {}

interface ConfA { String f(); }
interface ConfB { Integer f(); }
interface BadDiamond extends ConfA, ConfB {} // ERROR incompatible return types

interface PubIface {
    void run();
}

class PrivOverride implements PubIface {
    private void run() {} // ERROR weaker access
}
