// 6.3 scope of locals starts at the declarator, members are visible everywhere in the class
class Main {
    void f() {
        x = 1; // ERROR local used before its declaration
        int x = 0;
        int a = 1, b = a + 1, c = c0; // ERROR c0 is declared later
        int c0 = 2;
        later();
        Later l = new Later();
        Local z = null; // ERROR local class declared below
        class Local {}
        Local ok = null;
        x = field + l.v;
        for (int i = 0, j = i; j < 1; j++) {}
        int i = 9;
    }

    void later() {}
    int field = 1;
    class Later { int v; }
}
