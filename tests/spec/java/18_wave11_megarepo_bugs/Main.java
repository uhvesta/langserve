// 18.5, 14.20, 15.12, 8.9: Wave 11 general Mega-Repo type-checking and inference cases
package p;

import java.io.IOException;
import java.lang.annotation.RetentionPolicy;
import java.time.OffsetDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Arrays;
import java.util.Collections;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.Stream;

class Main {
    // 1. google-cloud-java TestUtils.java: recursive Stream.of(...).flatMap(s -> s).collect(...)
    static String messages(Throwable t, String indent) {
        return Stream.of(
                Stream.of(indent + t.getMessage()),
                Arrays.stream(t.getSuppressed()).map(tt -> messages(tt, indent + "  ")))
            .flatMap(s -> s)
            .collect(Collectors.joining("\n"));
    }

    static String callMessages(Throwable t) {
        return messages(t, "");
             //^ type: String
    }

    // 2. google-cloud-java Utils.java: Codec.of with method ref + lambda
    static class Codec<A, B> {
        static <A, B> Codec<A, B> of(Function<A, B> enc, Function<B, A> dec) { return null; }
    }

    static final DateTimeFormatter FMT = DateTimeFormatter.ISO_OFFSET_DATE_TIME;
    static final Codec<OffsetDateTime, String> CODEC = Codec.of(FMT::format, s -> OffsetDateTime.parse(s, FMT));
                                             //^ type: Codec<OffsetDateTime, String>
                                                           //^ type: Codec<OffsetDateTime, String>

    // 3. google-cloud-java multi-catch rethrow (e must be Throwable-compatible)
    static void multiCatchThrow(boolean flag) throws IOException {
        try {
            if (flag) throw new IllegalStateException();
            throw new IOException();
        } catch (IllegalStateException | IOException e) {
            throw e;
        }
    }

    // 4. intellij-community / liferay-portal ArrayUtil.mergeArrays / append overload preference
    static String[] mergeArrays(String[] a, String[] b) { return a; }
    static <T> T[] mergeArrays(T[] a, T[] b) { return a; }
    static class Ann {}

    static Ann[] testMerge(Ann[] a, Ann[] b) {
        a = mergeArrays(a, b);
          //^ type: Ann[]
        return a;
    }

    static boolean[] append(boolean[] a, String b) { return a; }
    static String[] append(String[] a, String[] b) { return a; }

    static String[] testAppend(String[] a, String[] b) {
        return append(a, b);
             //^ type: String[]
    }

    // 5. javapoet TypeSpec.java: enum constructor arguments with Collections.emptySet() / singleton(...)
    enum Kind {
        EMPTY(Collections.emptySet()),
                        //^ type: Set<RetentionPolicy>
        SINGLE(Collections.singleton(RetentionPolicy.RUNTIME));

        final Set<RetentionPolicy> s;
        Kind(Set<RetentionPolicy> s) { this.s = s; }
    }
}
