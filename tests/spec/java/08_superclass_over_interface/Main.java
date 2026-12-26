class Main {
    interface I {
        int size();
    }

    static class Base {
        public int size() { return 0; }
    }

    static class Sub extends Base implements I {}

    int f(Sub sub) {
        return sub.size();
                 //^ def: 7
    }
}
