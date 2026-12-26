// 8.4.8, 9.4 interface static methods, Object methods on interfaces, and parameterized base overrides
interface StaticHost {
    static void helper(String s) {}
}

class StaticUser implements StaticHost {
    static void helper(String s) {}
}

interface NonPublicObjectClone {
    int clone();
}

interface CloneBase extends Cloneable {
    Object clone() throws CloneNotSupportedException;
}

interface CloneSub extends CloneBase {}

abstract class ParamBase<A> {
    public void go(String s) {}
    public abstract void go(A a);
}

class ParamImpl extends ParamBase<String> {}

class Main {
    void f(CloneSub c, ParamImpl p) throws CloneNotSupportedException {
        Object o = c.clone();
        p.go("ok");
        StaticUser.helper("ok");
    }
}
