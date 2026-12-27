// 9.6 & 9.7: JDK @Target, @SafeVarargs, @Repeatable, @interface elements, non-constant values, TYPE_USE on var/void, record components
import java.lang.annotation.*;

@Target(ElementType.TYPE_USE)
@interface TA {}

@Target(ElementType.RECORD_COMPONENT)
@interface RC {}

@Target(ElementType.CONSTRUCTOR)
@interface CtorOnly {}

@SuppressWarnings("all")
@interface Suppressed {}

@FunctionalInterface // ERROR FunctionalInterface not applicable to annotation interface
@interface BadFI {
    int x();
}

@Override // ERROR Override not applicable to class
class BadOverride {
    @Override // ERROR Override not applicable to field
    int f;

    @SafeVarargs // ERROR SafeVarargs not applicable to field
    int g;

    @SafeVarargs
    static void badNonVarargs(int x) {} // ERROR SafeVarargs cannot be applied to non-varargs

    @SafeVarargs
    private final void okPrivFinal(int... x) {}

    @SafeVarargs
    private void okPriv(int... x) {}

    @SafeVarargs
    static void okStatic(int... x) {}

    @SafeVarargs
    BadOverride(int... x) {}

    @TA // ERROR TYPE_USE-only not applicable to void method
    void badVoid() {}

    void okAndBadLocals(String[] xs) {
        @TA var s = "hi"; // ERROR TYPE_USE-only not applicable to var
        for (@TA var item : xs) {
            int n = item.length();
        }
    }
}

final class FinalSafeVarargs {
    @SafeVarargs
    void badInstance(int... x) {} // ERROR non-final/static/private instance method even in final class

    @SafeVarargs
    final void okFinal(int... x) {}
}

@interface BadElements {
    int withParam(int x); // ERROR element cannot have parameters
    <T> int generic(); // ERROR element cannot be generic
    int withThrows() throws Exception; // ERROR element cannot have throws
    void retVoid(); // ERROR invalid return type void
    Object retObj(); // ERROR invalid return type Object
    int[][] ret2d(); // ERROR invalid return type int[][]
}

@interface DirectCycle {
    DirectCycle self(); // ERROR cyclic annotation element type
}

@interface CycA {
    CycB b(); // ERROR cyclic annotation element type
}

@interface CycB {
    CycA a();
}

@interface RepOkContainer {
    RepOk[] value();
}

@Repeatable(RepOkContainer.class)
@interface RepOk {}

@Target(ElementType.MODULE)
@interface ModContainer {
    ModRep[] value() default {};
}

@Repeatable(ModContainer.class)
@interface ModRep {}

@interface MissingValue {}

@Repeatable(MissingValue.class) // ERROR container must declare value()
@interface BadRep1 {}

@interface WrongValueType {
    int[] value();
}

@Repeatable(WrongValueType.class) // ERROR container value() wrong return type
@interface BadRep2 {}

@interface ExtraNoDefault {
    BadRep3[] value();
    String extra();
}

@Repeatable(ExtraNoDefault.class) // ERROR container extra element without default
@interface BadRep3 {}

@Target({ElementType.TYPE, ElementType.METHOD})
@interface WiderContainer {
    NarrowRep[] value();
}

@Target(ElementType.TYPE)
@Repeatable(WiderContainer.class) // ERROR container targets exceed repeatable
@interface NarrowRep {}

@Retention(RetentionPolicy.SOURCE)
@interface ShortContainer {
    LongRep[] value();
}

@Retention(RetentionPolicy.RUNTIME)
@Repeatable(ShortContainer.class) // ERROR repeatable retention longer than container
@interface LongRep {}

@interface UndocContainer {
    DocRep[] value();
}

@Documented
@Repeatable(UndocContainer.class) // ERROR repeatable is @Documented while container is not
@interface DocRep {}

@interface NonInhContainer {
    InhRep[] value();
}

@Inherited
@Repeatable(NonInhContainer.class) // ERROR repeatable is @Inherited while container is not
@interface InhRep {}

record RecOk(@RC @TA int x) {}
record RecBad(@CtorOnly int x) {} // ERROR CONSTRUCTOR not applicable to record component
