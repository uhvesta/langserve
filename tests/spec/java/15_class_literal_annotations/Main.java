// 15.8.2 class literals disallow type annotations
import java.lang.annotation.*;

@Target(ElementType.TYPE_USE)
@interface TA {}

class Main {
    void m() {
        Class<?> ok1 = int.class;
        Class<?> ok2 = int[].class;
        Class<?> ok3 = String.class;
        Class<?> c1 = @TA int.class; // ERROR no annotations on dot class
        Class<?> c2 = int @TA [].class; // ERROR no annotations on dot class
        Class<?> c3 = @TA String.class; // ERROR no annotations on dot class
    }
}
