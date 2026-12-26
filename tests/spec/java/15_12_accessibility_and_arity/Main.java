// 15.12.1 applicable members: inaccessible overloads are ignored, instance from static is an error
class Helper {
    private int pick(int i) { return i; }
    String pick(long l) { return ""; }
    static void s() {}
    void inst() {}
}

interface Api { static void make() {} }

class Main {
    void f() {
        Helper h = new Helper();
        var a = h.pick(1);
          //^ type: String
        h.s();
        Helper.s();
        Helper.inst(); // ERROR instance method from a type name
        ((Api) null).make(); // ERROR static interface method through an instance
        Api.make();
        h.pick("x"); // ERROR no applicable method
        h.missing(); // ERROR unknown method
        int[] arr = new int[1];
        int[] c = arr.clone();
        arr.equals(arr);
        arr.size(); // ERROR arrays have no size
    }

    static void g() {
        f(); // ERROR non-static from static
        new Main().f();
    }
}
