class A {
    static class Key<T> {}
    static class Ast<S extends Ast<S, L, N>, L extends Node<S, L, N>, N> { <T> T read(Key<T> k) { return null; } }
    static abstract class Node<S extends Ast<S, L, N>, L extends Node<S, L, N>, N> { abstract S getAst(); }
    static final Key<Boolean> K = new Key<>();
    static boolean f(Node<?, ?, ?> n, Key<String> k) { Boolean b = n.getAst().read(K); String s = n.getAst().read(k); return b != null && s != null; }
}
