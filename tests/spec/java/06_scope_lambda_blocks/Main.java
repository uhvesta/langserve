// 6.3: the body of a lambda after the colon of a conditional
import java.util.function.*;

class Main {
    static Function<String, Integer> f(boolean b, int k) {
        return b ?
            (mods) -> {
                int impl = mods.length();
                return impl;
            } :
            (mods) -> {
                int impl = mods.length() + k;
                  //^ type: int
                final int two = impl * 2;
                return impl + two;
                     //^ def: 12
            };
    }
}
