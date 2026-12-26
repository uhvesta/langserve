import java.util.Arrays;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import java.util.stream.Stream;

class Main {
    static String joinClasses(Function<? super Class<?>, ? extends String> mapper, Class<?>... classes) {
        Stream<Class<?>> s = Arrays.stream(classes);
                                  //^ type: Stream<Class<?>>
        return s.map(c -> c == null ? "null" : mapper.apply(c))
               //^ type: Stream<String>
                .collect(Collectors.joining(", "));
               //^ type: String
    }

    static IntStream streamInts(int[] xs) {
        return Arrays.stream(xs);
                    //^ type: IntStream
    }
}
