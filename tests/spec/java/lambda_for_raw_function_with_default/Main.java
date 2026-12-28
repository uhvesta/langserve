import java.util.List;

interface Fun<Param, Result> extends java.util.function.Function<Param, Result> {
    Result fun(Param param);

    @Override
    default Result apply(Param param) { return fun(param); }
}

interface Later<T> { <S> Later<S> then(Fun<? super T, ? extends S> done); }

interface Build<T> { Build<T> named(Fun<? super T, String> namer); }

// The parameters of a raw type are erased, those of its functions too (JLS 4.8).
class Main {
    void m(Build builder, Later later, Build<String> whole) {
        builder.named(o -> {
            if (o instanceof String) { return "a" + o; }
            return o.toString();
        });
        later.then(o -> {
            if (((List<?>)o).isEmpty()) { return 1; } else { return o; }
        });
        builder.named((a, b) -> a); // ERROR
        whole.named(o -> { return 1; }); // ERROR
    }
}
