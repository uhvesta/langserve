// 8.4.8 methods from a superclass implement interface methods, with access and static rules
interface Run { void run(); }
interface Get<T> { T get(); }

class PublicBase {
    public void run() {}
    public String get() { return ""; }
}

class PackageBase {
    void run() {}
}

class StaticBase {
    public static void run() {}
}

class A extends PublicBase implements Run, Get<String> {}
class B extends PackageBase implements Run {} // ERROR inherited run is not public
class C extends StaticBase implements Run {} // ERROR static method cannot implement
class D extends PublicBase implements Get<Integer> {} // ERROR String is not Integer
class E extends PackageBase implements Run {
    @Override public void run() {}
}
class F implements Run {
    void run() {} // ERROR weaker than public
}
class G implements Get<int[]> {
    public int[] get() { return new int[0]; }
}
