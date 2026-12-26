import com.google.common.collect.ImmutableList;
class A extends RuntimeException {
    final ImmutableList<Integer> bad;
    A(String m) { this(m, ImmutableList.of()); }
    A(String m, Integer x) { this(m, ImmutableList.of(x)); }
    A(String m, Iterable<? extends Integer> xs) { super(m); this.bad = ImmutableList.copyOf(xs); }
}
