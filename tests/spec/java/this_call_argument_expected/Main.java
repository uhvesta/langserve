import java.util.Collections;
import java.util.List;
import java.util.Set;

interface Call {}

interface Match extends Call {}

// `this(...)` can only mean the second constructor, so its last parameter says what the empty set is of.
class Main {
    Main(Match wanted, Call actual, Integer... more) {
        this(wanted, Collections.singletonList(actual), more, Collections.emptySet());
        //                       ^ type: List<Call>
        //                                                                ^ type: Set<String>
    }

    Main(Match wanted, List<Call> actuals, Integer[] more, Set<String> full) {}

    Main(Match wanted, Integer[] more, Set<String> full) {
        this(wanted, Collections.singletonList(1), more, full); // ERROR wrong-arguments
    }
}
