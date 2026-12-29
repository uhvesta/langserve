import java.util.Comparator;

class Main extends Imp {
    // The supertypes of a raw type are erased (JLS 4.8), so this overrides `Comparator.compare`.
    public int compare(Object a, Object b) { return 0; }
}

class Sub extends Imp<String> {
    public int compare(Object a, Object b) { return 0; } // ERROR erasure-clash
}

class Imp<T> implements Comparator<Integer> {
    public int compare(Integer a, Integer b) { return 1; }
}
