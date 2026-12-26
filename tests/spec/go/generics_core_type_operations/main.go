// Index, call, send, receive and range on type parameters need one shared shape.
package p

type MyFunc func(int) string

func Call[F ~func(int) string](f F) string { return f(1) }
func Idx[S ~[]byte | ~string](s S, i int) byte { return s[i] }
func Ln[S ~[]int | ~string | ~map[int]int](s S) int { return len(s) }
func Send[C ~chan int | ~chan<- int](c C) { c <- 1 }
func Recv[C ~chan int | ~chan<- int](c C) int { return <-c } // ERROR send-only in type set
func Range[S ~[]int](s S) {
	for _, v := range s {
		var n int = v
		_ = n
	}
}
func Mixed[S ~[]int | ~[]string](s S) {
	for range s { // ERROR no common underlying type
	}
}
func Ap[S ~[]E, E any](s S, e E) S { return append(s, e) }
func Mk[S ~[]int]() S              { return make(S, 3) }
func Cl[M ~map[string]int](m M)     { clear(m); delete(m, "a") }

func use() {
	var f MyFunc
	_ = Call(f)
	_ = Idx("abc", 0)
	x := Ap([]string{}, "a")
	_ = x
	//  ^ type: []string
	y := Mk[[]int]()
	_ = y
	//  ^ type: []int
}
