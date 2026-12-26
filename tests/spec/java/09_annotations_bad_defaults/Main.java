// 9.6.2 & 9.7.1: disallowed non-constant annotation element default values
@interface BadDefaults {
    String defNull() default null; // ERROR null default
    String defCall() default BadElemHelper.helper(); // ERROR method call in default
    Runnable defLam() default () -> {}; // ERROR lambda in default
    String[] defNew() default new String[0]; // ERROR new in default
}

class BadElemHelper {
    static String helper() { return ""; }
}
