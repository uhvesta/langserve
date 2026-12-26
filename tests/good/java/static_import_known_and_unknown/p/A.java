package p;
import static com.google.common.truth.Truth.assertThat;
import static p.IntSubject.assertThat;
class A {
    void f(boolean b, long n) { assertThat(b).isTrue(); assertThat(n).isEqualTo(1L); assertThat(3).isZero(); }
}
