package lib;

public class Dto {
    protected Kind Kind;
    protected int count;

    public enum Kind {
        A, B;
        public static Kind create(String s) { return A; }
    }
}
