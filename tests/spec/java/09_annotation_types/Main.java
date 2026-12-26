// 9.6 and 9.7 annotation declarations, element values, targets and repetition
import java.lang.annotation.*;

@Target(ElementType.METHOD)
@interface OnMethod {}

@interface Tag {
    String value();
    int[] codes() default {};
    Class<?> type() default Object.class;
}

@interface Plain {}

@Retention(RetentionPolicy.RUNTIME)
@Repeatable(Marks.class)
@interface Mark { int value(); }

@Retention(RetentionPolicy.RUNTIME)
@interface Marks { Mark[] value(); }

@Tag("ok")
class Main {
    static final String NAME = "n";
    String dyn = "d";

    @Tag(value = NAME, codes = 1, type = String.class)
    int a;

    @Tag(value = "x", codes = {1, 2})
    void b() {}

    @Mark(1) @Mark(2) void repeated() {}

    @OnMethod // ERROR not applicable to a field
    int c;

    @Plain @Plain // ERROR Plain is not repeatable
    void d() {}

    @Tag // ERROR value is missing
    void e() {}

    @Tag(dyn) // ERROR not a constant
    void f() {}

    @Tag(value = "v", missing = 1) // ERROR no such element
    void g() {}

    @Tag(value = null) // ERROR null is not allowed
    void h() {}

    @Override // ERROR overrides nothing
    public String toSting() { return ""; }
}
