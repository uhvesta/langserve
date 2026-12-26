import java.util.Collections;
import java.util.List;
import java.util.stream.Stream;

class Main {
    static class Box<A, B> {
        Box(A a, B b) {}
    }

    <T> List<T> id(T x) {
        return Collections.singletonList(x);
    }

    List<Integer> emptyInts() {
        return Collections.emptyList();
                         //^ type: List<Integer>
    }

    void f(String a, Integer b) {
        List<String> xs = Collections.emptyList();
                                    //^ type: List<String>
        var box = new Box<>(a, b);
          //^ type: Box<String, Integer>
        String[] arr = Stream.of("a").toArray(String[]::new);
                                    //^ type: String[]
    }
}
