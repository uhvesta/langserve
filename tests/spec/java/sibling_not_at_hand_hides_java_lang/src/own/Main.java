package own;

class Main {
    long id(Module m) { return m.getId(); }

    int no(String s) { return s.getId(); } // ERROR unknown-member
}
