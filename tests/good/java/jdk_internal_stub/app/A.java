package app;
import com.sun.tools.javac.util.List;
class A {
    void f(List<String> xs) {
        List<String> ys = List.nil();
        for (String x : xs) {}
    }
}
