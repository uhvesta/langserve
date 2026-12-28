// A method of a superclass, abstract too, comes before the default of an interface it overrides (JLS 8.4.8): no conflict.
interface Gen<T> {
    default String about() { return null; }
}

interface Template {
    String about();
}

abstract class Base<T> implements Gen<T> {}

abstract class Web<T> extends Base<T> {
    @Override
    public abstract String about();
}

abstract class Good<T> extends Web<T> implements Template {}

abstract class Own<T> extends Base<T> implements Template {
    public abstract String about();
}

abstract class Bad<T> extends Base<T> implements Template {} // ERROR default-conflict
