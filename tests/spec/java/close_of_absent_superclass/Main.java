import lib.Registry;

// `close` may be the superclass's, which is not at hand and need not throw what that of AutoCloseable does.
class Main {
    static class Closing extends Registry implements AutoCloseable {}

    interface Plain extends AutoCloseable {}

    void ok() {
        try (Closing c = new Closing()) {
            c.toString();
        }
    }

    void no(Plain p) {
        try (Plain c = p) { // ERROR
            c.toString();
        }
    }
}
