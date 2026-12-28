package app;

import java.lang.invoke.MethodHandle;

class Main {
    static Object f(MethodHandle h) throws Throwable {
        MethodHandle g = h.bindTo("");
                         //^ type: MethodHandle
        return g.invokeExact();
    }
}
