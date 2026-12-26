// 11.2 and 8.4.6 a thrown type variable stays unreported at the call
class Main {
    interface Action<R, X extends Throwable> { R run() throws X; }

    static <R, X extends Exception> R call(Action<R, X> a) throws X { return a.run(); }

    void g(Action<Integer, Exception> a) {
        call(a); // ERROR unreported Exception
    }

    <X extends Exception> void h(Action<Integer, X> a) throws X {
        call(a);
    }

    <X extends Exception> void i(Action<Integer, X> a) {
        call(a); // ERROR unreported X
    }
}
