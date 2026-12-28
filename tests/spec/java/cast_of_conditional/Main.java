import java.util.Collections;
import java.util.List;

class Main {
    @SuppressWarnings("unchecked")
    static List<String> one(boolean none, List<String> l) {
        return (List<String>) (none ? Collections.<List<String>>emptyList() : l);
    }

    static Integer neither(boolean none, String a, String b) {
        return (Integer) (none ? a : b); // ERROR type-mismatch
    }
}
