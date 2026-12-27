// Gap test (commons-fileupload FileItemFactory.java:39,219 & AbstractFileUpload.java:519):
// Known pre-W14b gap: Factory<I>.Builder<I, ?> vs Factory.Builder<I, B>.
class Main {
    interface Factory<I> {
        abstract class Builder<I, B extends Builder<I, B>> {
            @SuppressWarnings("unchecked")
            B setName(String n) { return (B) this; }
            I get() { return null; }
        }

        <B extends Builder<I, B>> Builder<I, B> builder();
    }

    static <I> void f(Factory<I> fac) {
        var item = fac.builder().setName("a").get();
    }
}
