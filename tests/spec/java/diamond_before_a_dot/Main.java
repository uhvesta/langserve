import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

// What a `.` follows is no poly expression: the type around the whole says nothing of its type arguments (JLS 15.9).
class Main {
    static class Room {}

    static class Model {}

    static Room convert(Model m) { return null; }

    static Model convert(Room m) { return null; }

    static class Paged<T> {
        Paged(Supplier<List<T>> a) {}

        Paged(Supplier<List<T>> a, Function<String, List<T>> b) {}

        <S> Paged<S> mapPage(Function<T, S> f) { return null; }
    }

    List<Model> single() { return null; }

    List<Model> next(String s) { return null; }

    Paged<Room> rooms() { return new Paged<>(() -> single(), n -> next(n)).mapPage(f -> convert(f)); }

    void first(Collection<List<String>> r) {
        List<String> a = new ArrayList<>(r).get(0);
        String s = new ArrayList<>(r).get(0); // ERROR
    }

    List<String> direct(Collection<Integer> r) {
        return new ArrayList<>(r); // ERROR
    }
}
