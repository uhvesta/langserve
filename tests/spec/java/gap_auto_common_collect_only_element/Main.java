// Gap test (auto-common AnnotationMirrors:51,65 & BasicAnnotationProcessor:687,730,851):
// Known gap: Equiv<Iterable> vs Equiv<Iterable<String>>, and String vs capture of ? extends String.
import java.util.Set;
import java.util.stream.Collector;

class Main {
    static class Equiv<T> {
        final <S extends T> Equiv<Iterable<S>> pairwise() {
            return null;
        }
    }

    static Equiv<String> strEquiv() {
        return null;
    }

    static Equiv<Iterable<String>> testPairwise() {
        return strEquiv().pairwise();
    }

    static <T> Collector<T, ?, T> onlyElement() {
        return null;
    }

    static String testOnlyElement(Set<? extends String> s) {
        return s.stream().collect(onlyElement());
    }
}
