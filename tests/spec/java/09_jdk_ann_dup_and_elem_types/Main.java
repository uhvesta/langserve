// 9.7.1 & 9.7.5 duplicate non-repeatable JDK annotations and annotation element type checks
package p;

@interface Tag {
    String[] names();
    int count() default 0;
}

class Main {
    @Override
    @Override // ERROR java.lang.Override is not repeatable
    public String toString() {
        return "";
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    void ok() {}

    @SuppressWarnings({
        "unchecked",
        42 // ERROR int cannot be converted to String
    })
    void badSuppress() {}

    @Tag(names = {"a", "b"}, count = 3)
    void okTag() {}

    @Tag(
        names = {
            "a",
            123 // ERROR int cannot be converted to String
        },
        count = "nope" // ERROR String cannot be converted to int
    )
    void badTag() {}
}
