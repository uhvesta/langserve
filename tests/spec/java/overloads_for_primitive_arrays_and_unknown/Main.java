import java.util.List;

class Main {
    static List<Boolean> of(boolean[] a) { return null; }

    static List<Integer> of(int[] a) { return null; }

    static <E> List<E> of(E... a) { return null; }

    List<String> yes(Absent p) { return of(p.values()); }

    List<String> no(int[] a) { return of(a); } // ERROR type-mismatch
}
