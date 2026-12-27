// Gap test (junit-platform KotlinReflectJvmUtils.java:168-170):
// Known gap: javac prints KClass<?>, langserve pre-W14b printed KClass<? extends Object>.
class Main {
    interface KClass<T> {
        boolean isValue();
    }

    static <T> KClass<T> getKClass(Class<T> c) {
        return null;
    }

    static void f(Object value) {
        var kc = getKClass(value.getClass());
//          ^ type: KClass<?>
        if (kc.isValue()) {}
    }
}
