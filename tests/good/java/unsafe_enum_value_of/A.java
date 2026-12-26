class A {
    @SuppressWarnings({"unchecked", "rawtypes"})
    static Object parse(Class<?> c, String v) { final Class rawType = c; return Enum.valueOf(rawType, v); }
}
