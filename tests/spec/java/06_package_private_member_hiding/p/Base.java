package p;

public class Base implements Iface {
    static class Entry {}

    protected String pick(String a) {
        return a;
    }

    public String pick(String... a) {
        return a.length == 0 ? "" : a[0];
    }

    int pkgMethod() {
        return 1;
    }
}
