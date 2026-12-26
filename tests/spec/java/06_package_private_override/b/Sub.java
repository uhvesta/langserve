// 8.4.8.1 a package-private method is not overridden from another package
package b;

import a.Base;

public class Sub extends Base {
    public int hook() { return 1; }
    private void kind() {}

    static void use(Sub s) {
        int h = s.hook();
        Base b = s;
        b.hook(); // ERROR not visible outside package a
        Base.drive(s);
    }
}

class Claims extends Base {
    @Override // ERROR does not override anything
    void hook() {}
}
