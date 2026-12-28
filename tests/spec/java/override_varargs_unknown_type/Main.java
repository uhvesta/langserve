// 8.4.2: whether a method overrides is not known when a parameter's type is not
import lib.missing.Filter;

interface Server {
    void deploy(String s, Filter... filters);
    void one(Filter f);
    void two(java.util.List<Filter[]> f);
}

class Impl implements Server {
    @Override public void deploy(String s, Filter... filters) {}
    @Override public void one(Filter f) {}
    @Override public void two(java.util.List<Filter[]> f) {}
}
