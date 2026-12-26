import java.lang.reflect.TypeVariable;
abstract class A<T> {
    private static final TypeVariable<Class<A>> T = A.class.getTypeParameters()[0];
    static String show(TypeVariable<?> v) { return v.getName(); }
    String s() { return show(T); }
}
