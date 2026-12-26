// For statements with range clause: iterator functions and the values they yield.
package p

type Seq[V any] func(yield func(V) bool)
type Seq2[K, V any] func(yield func(K, V) bool)
type Tree struct{}

func (Tree) All(yield func(string, int) bool) {}
func zero(func() bool)                        {}

func Count(n int) Seq[int] { return nil }

func use(t Tree, s2 Seq2[byte, error]) {
	for x := range Count(3) {
		var v = x
		_ = v
		//  ^ type: int
	}
	for k, n := range t.All {
		var a, b = k, n
		_ = a
		//  ^ type: string
		_ = b
		//  ^ type: int
	}
	for k := range s2 {
		var a = k
		_ = a
		//  ^ type: byte
	}
	for range zero {
	}
	for range Count(1) {
	}
	for x := range zero { // ERROR yields no values
		_ = x
	}
	for a, b := range Count(2) { // ERROR yields one value
		_, _ = a, b
	}
	var s string
	for s = range t.All {
	}
	var i int
	for i = range t.All { // ERROR string is not int
	}
	_, _ = s, i
}
