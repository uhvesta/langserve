// 9.6 and 9.7 type annotations, scoping constructs, duplicate elements, and repeatability
import java.lang.annotation.*;

@Target(ElementType.TYPE_USE)
@interface TA {}

@Target(ElementType.TYPE_USE)
@interface TB {}

@interface Decl {
    int x();
    int y() default 0;
}

class Outer {
    static class StaticInner {}
    class Inner {}
}

class Main {
    @TA Outer.StaticInner bad1; // ERROR scoping construct cannot be annotated
    Outer.@TA StaticInner ok1;
    @TA Outer.Inner ok2;

    @Decl(x = 1, x = 2) // ERROR duplicate annotation element
    int f;

    @TA @TA String dupTypeAnn; // ERROR TA is not repeatable
    @TA String @TA [] okArrayAnn;

    void m() {
        String[] arr = new String @TA @TA [5]; // ERROR TA is not repeatable
    }
}
