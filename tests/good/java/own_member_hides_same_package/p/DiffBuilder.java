package p;
public class DiffBuilder<T> implements Builder<String> {
    public static final class Builder<T> { private T left; public Builder<T> left(T l) { left = l; return this; } }
    public String build() { return ""; }
}
