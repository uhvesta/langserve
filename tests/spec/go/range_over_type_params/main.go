// For statements with range clause: a type parameter ranges if its types share an underlying type.
package p

type Int interface{ ~int | ~int64 }
type It[V any] interface{ ~func(func(V) bool) }

type MySeq func(func(string) bool)

func A[S It[V], V any](s S) (out []V) {
	for v := range s {
		out = append(out, v)
	}
	return
}

func B[M ~map[K]V, K comparable, V any](m M) (k K, v V) {
	for k, v = range m {
	}
	return
}

func C[T ~int](n T) (last T) {
	for i := range n {
		last = i
	}
	return
}

func use(s MySeq) {
	x := A(s)
	_ = x
	//  ^ type: []string
	k, v := B(map[int]string{})
	_ = k
	//  ^ type: int
	_ = v
	//  ^ type: string
}
