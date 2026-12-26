// 4.5.1, 10.7, 14.20, 14.30.3, 18.4, 9.6.4.1: recursive wildcards, array clone mref, multi-catch LUB, qualified @Target, untargeted ann on type param, nested record pattern dominance
package p;

import java.lang.annotation.ElementType;
import java.util.List;

class Main {
    static class Tree<T extends Tree<?>> {
        final List<T> children;
        Tree(List<T> children) { this.children = children; }
    }

    static abstract class Node<T extends Node<T>> {}
    static class ArrNode extends Node<ArrNode> {}
    static class ObjNode extends Node<ObjNode> {}

    void wildcards(Tree<?> tree, boolean cond, ArrNode an, ObjNode on) {
        int c = tree.children.get(0).children.get(0).children.size();
          //^ type: int
        Node<?> n = cond ? an : on;
    }

    interface IntArrayClone {
        int[] copy();
    }

    void cloneMref(int[] a) {
        IntArrayClone c = a::clone;
        int[] b = c.copy();
        int len = b.length;
          //^ type: int
    }

    interface HasTag { String tag(); }
    static class ExBase extends Exception {}
    static class ExA extends ExBase implements HasTag, AutoCloseable {
        public String tag() { return "a"; }
        public void close() {}
    }
    static class ExB extends ExBase implements HasTag, AutoCloseable {
        public String tag() { return "b"; }
        public void close() {}
    }

    void throwAB(boolean b) throws ExA, ExB {
        if (b) throw new ExA(); else throw new ExB();
    }

    void multiCatch(boolean b) throws Exception {
        try {
            throwAB(b);
        } catch (ExA | ExB e) {
            HasTag h = e;
            String t = e.tag();
            try (AutoCloseable ac = e) {
                int len = t.length();
                  //^ type: int
            }
        }
    }

    interface Extra {}
    static class Impl implements Extra {}
    static <P extends ExBase & Extra> P pick(boolean b) { return null; }

    void retOnlyTvar() {
        ExBase x = pick(true);
    }

    @interface Untargeted {}
    class Holder<@Untargeted X> {
        <@Untargeted Y> void m() {}
    }

    @java.lang.annotation.Target(java.lang.annotation.ElementType.TYPE_USE)
    @interface TU {}
    class B {}
    void typeUseArr() {
        @TU B @TU[] arr = new @TU B @TU[0];
    }

    record Inner(Object o) {}
    record Outer(Inner inner) {}

    int recPat(Outer x) {
        return switch (x) {
            case Outer(Inner(Object o)) -> 1;
            case Outer(Object o) -> 2;
        };
    }

    int recPatBad(Outer x) {
        return switch (x) {
            case Outer(Object o) -> 1;
            case Outer(Inner(Object o)) -> 2; // ERROR dominated
        };
    }
}
