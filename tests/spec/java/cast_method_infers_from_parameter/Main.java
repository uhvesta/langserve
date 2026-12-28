// 18.5.2: an argument whose own type is only decided by the parameter it is passed to
import java.time.temporal.*;

class Main {
    static <T extends Temporal & Comparable<? super T>> T until(T t, int goal) { return t; }
    @SuppressWarnings("unchecked")
    static <T extends Temporal & Comparable<? super T>> T cast(Temporal t) { return (T) t; }

    static Temporal f(Temporal t) {
        t = until(cast(t), 3);
        return t;
    }
}
