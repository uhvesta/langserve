// 18.2, 18.5: wildcard capture in call args, upper-bound projection in call args, and array getClass() capture
package p;

import java.util.Map;
import java.util.Objects;
import java.util.function.Function;

class Main {
    static String applyNonNull(Function<? super String, String> fn, String arg) {
        Function<? super String, String> checked = Objects.requireNonNull(fn, "fn");
        var inferred = Objects.requireNonNull(fn, "fn");
          //^ type: Function<? super String, String>
        var applied = checked.apply(arg);
          //^ type: String
        return applied + inferred.apply(arg);
    }

    static boolean entryChecks(Map.Entry<?, ?> e, Object k) {
        boolean isNull = e.getKey() == null;
        boolean eq = k.equals(e.getKey());
        var keyUpper = Objects.requireNonNull(e.getKey());
          //^ type: Object
        return isNull || eq || keyUpper != null;
    }

    static Class<? extends Object[]> arrayClass(Object[] arrayOfType) {
        Class<? extends Object[]> cls = arrayOfType.getClass();
        var clsVar = arrayOfType.getClass();
          //^ type: Class<? extends Object[]>
        return cls != null ? cls : clsVar;
    }
}
