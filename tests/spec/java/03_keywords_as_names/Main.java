// 3.9 contextual keywords work as identifiers, underscore alone does not
class Main {
    int var = 1;
    int record = 2;
    int yield = 3;
    int sealed = 4;
    int permits = 5;
    int module = 6;
    int when = 7;
    int to = 8;

    void f() {
        int open = var + record + yield + sealed + permits + module + when + to;
        Object o = open;
        switch (o) {
            case Integer when when when > 0 -> {}
            default -> {}
        }
    }

    void g() {
        int _ = 1; // ERROR underscore is a keyword
    }
}
