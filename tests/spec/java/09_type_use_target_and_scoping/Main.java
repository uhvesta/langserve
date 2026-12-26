// JLS 9.6.4.1 / 9.7.4: TYPE_USE/TYPE_PARAMETER @Target applicability, scoping annotations, and multi-annotations
import java.lang.annotation.ElementType;
import java.lang.annotation.Repeatable;
import java.lang.annotation.Target;
import java.util.ArrayList;
import java.util.List;

@Target(ElementType.FIELD)
@interface FieldOnly {}

@interface DefaultTarget {}

@Target(ElementType.TYPE_USE)
@Repeatable(TAs.class)
@interface TA {}

@Target(ElementType.TYPE_USE)
@interface TAs {
    TA[] value();
}

@Target(ElementType.TYPE_USE)
@interface TB {}

class Outer {
    static class SInner {}
    class IInner {}
}

class Generic<@FieldOnly T> { // ERROR annotation not applicable
    void typeUseErrors() {
        List<@FieldOnly String> l1 = new ArrayList<@DefaultTarget String>(); // ERROR annotation not applicable
        Object e1 = new @FieldOnly Object(); // ERROR annotation not applicable
        Object e2 = new @DefaultTarget int[5]; // ERROR annotation not applicable
        String @FieldOnly [] s1 = null; // ERROR annotation not applicable
        String @TA @TA [] s2 = null;
        String @TA @TA [] @TA @TA [] s3 = null;
    }

    @TB Outer.SInner badRet() { return null; } // ERROR scoping construct
    void badParam(@TB Outer.SInner p) {} // ERROR scoping construct
    void badLocal() {
        @TB Outer.SInner x = null; // ERROR scoping construct
        List<@TB Outer.SInner> xs = null; // ERROR scoping construct
    }

    void badRecv(@FieldOnly Generic<T> this) {} // ERROR annotation not applicable
    void okRecv(@TA Generic<T> this) {}
    void okInner(Outer.@TB IInner p) {}
}
