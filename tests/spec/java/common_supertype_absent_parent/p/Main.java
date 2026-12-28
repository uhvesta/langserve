package p;

import lib.missing.Ast;

// What two types have in common cannot be told when a supertype of one is not at hand.
interface Stats extends Ast {}

interface File extends Ast {}

interface Near extends Psi {}

interface Far {}

class Main {
    @SafeVarargs
    static <T extends Psi> T up(Psi from, Class<? extends T>... kinds) { return null; }

    static <T> T first(T a, T b) { return a; }

    static void ok(Psi p, Stats s, File f) {
        Psi a = up(p, Stats.class, File.class);
        Psi b = first(s, p);
        Ast c = first(s, f);
        Psi d = first(p, first(f, p));
    }

    static void known(Near n, Far f) {
        Psi a = first(n, n);
        Psi b = first(n, f); // ERROR type-mismatch
        String s = first(n, n); // ERROR type-mismatch
    }
}
