// 15.12.2: which overload is meant is not known when the type of an argument is not
package app;

import java.util.List;
import web.Customizer;
import web.Portlet;
import web.Request;

class Main {
    static class Failed extends Exception { }

    static String url(Portlet p) throws Failed { return ""; }
    static String url(Request r) { return ""; }

    static String host(boolean secure) { return ""; }
    static String host(Request r) throws Failed { return ""; }

    static List<Boolean> list(boolean[] a) { return null; }
    static <E> List<E> list(E... a) { return null; }

    static String both(Portlet p) throws Failed { return ""; }
    static String both(Request r) throws Failed { return ""; }

    static String same(Request r) { return both(r); } // ERROR both throw it

    interface Source { Request request(); String[] values(Request r); }

    static String f(Source s) { return url(s.request()); }

    static String g(Request r) {
        try { return host(r); } catch (Failed x) { return ""; }
    }

    static List<String> h(Request r, Source s) { return list(s.values(r)); }

    interface Wrapper<S> { }
    interface Listener<S> { }

    static <S> Customizer<S, Wrapper<S>> wrapper() { return null; }

    static <S> S open(Class<? super S> c, Listener<S> l) { return null; }
    static <R, S> S open(Class<? super R> c, Customizer<R, S> z) { return null; }

    static Wrapper<Number> w;

    static void k() { w = open(Number.class, Main.<Number>wrapper()); }
}
