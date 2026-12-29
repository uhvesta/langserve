import java.io.Serializable;
import java.lang.annotation.ElementType;
import java.lang.annotation.Target;

@Target(ElementType.TYPE_USE)
@interface Tag { String value() default ""; int n() default 0; }

class Base { int b; }

class Main extends @Tag("base") Base implements @Tag(value = "s", n = 1) Serializable, @Tag("c") Cloneable {
    int m() { return b; }

    Cloneable c() { return this; }

    Runnable no() { return this; } // ERROR type-mismatch
}
