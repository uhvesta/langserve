// 8.8.7 explicit constructor invocation must be the first statement in a constructor
class Base {
    Base(int x) {}
}

class Child extends Base {
    int a;

    Child() {
        super(1);
    }

    Child(int x) {
        this.a = x;
        super(x); // ERROR call to super must be first statement
    }

    Child(String s) { // ERROR constructor Base cannot be applied
        if (s.isEmpty()) {
            super(0); // ERROR call to super must be first statement
        }
    }

    Child(boolean b) {
        int y = 0;
        this(); // ERROR call to this must be first statement
    }
}
