// 15.27.1 lambda parameter lists are all var, all typed or all implicit
import java.util.function.*;

class Main {
    void f() {
        BiFunction<Integer, Integer, Integer> a = (var x, y) -> 0; // ERROR mixed var and implicit
        BiFunction<Integer, Integer, Integer> b = (Integer x, y) -> 0; // ERROR mixed typed and implicit
        Function<Integer, Integer> c = var x -> x; // ERROR var needs parentheses
        BiFunction<Integer, Integer, Integer> d = (x, y) -> x;
    }
}
