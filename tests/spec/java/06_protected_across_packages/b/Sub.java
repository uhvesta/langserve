// 6.6.2 protected access from another package: only through the subclass's own type
package b;

import a.Base;

public class Sub extends Base {
    public Sub() {
        super();
    }

    void use(Sub s, SubSub t, Base b) {
        value = 1;
        this.value = 2;
        s.value = 3;
        t.value = 4;
        b.value = 5; // ERROR qualifier must be Sub or a subclass
        b.act(); // ERROR same rule for methods
        s.act();
        super.act();
        total = 6;
        Base.total = 7;
        Helper h = new Helper();
        new Base(); // ERROR protected constructor outside super call
        new Base(1);
        new Base() {};
        packageOnly = 1; // ERROR package access
        s.internal(); // ERROR package access
    }
}

class SubSub extends Sub {}

class Unrelated {
    void f(Sub s) {
        s.value = 1; // ERROR not a subclass of Base
        int t = Base.total; // ERROR not a subclass
    }
}
