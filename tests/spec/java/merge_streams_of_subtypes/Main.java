// 18.5.1: Stream.of over streams of two subtypes, flattened
import static java.util.function.Function.identity;
import java.util.stream.*;

class Main {
    sealed interface Decl { record M(String s) implements Decl {} record F(Integer i) implements Decl {} }

    static Stream<Decl> all(Stream<String> a, Stream<Integer> b) {
        return Stream.of(a.map(Decl.M::new), b.map(Decl.F::new), b.map(Decl.F::new)).flatMap(identity());
    }
}
