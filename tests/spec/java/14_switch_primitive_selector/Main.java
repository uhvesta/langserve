// 14.11 long, float and boolean selectors are not available without preview
class Main {
    void f(long l) {
        switch (l) { // ERROR long selector
            default -> {}
        }
    }
    void g(boolean b) {
        int x = switch (b) { // ERROR boolean selector
            default -> 0;
        };
    }
}
