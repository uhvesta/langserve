package a;

public class Holder {
    protected Kind Kind;

    public enum Kind { A; public static Kind create(String s) { return A; } }
}
