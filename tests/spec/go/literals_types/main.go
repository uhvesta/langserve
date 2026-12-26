// Composite literals: the type's underlying type must allow a literal.
package p

type N int
type L []int
type G[T any] struct{ v T }
type A = G[int]

var a = N{} // ERROR invalid composite literal type
var b = L{1, 2}
var c = G[string]{v: "a"}
var d = A{v: 1}
var e = G{v: 1} // ERROR generic type without instantiation
var f = *int{} // ERROR cannot indirect a literal of int
var g = &L{}
var h = struct{ a, b int }{1, 2}
var i = func(){} // function literal, not composite

func gen[T ~struct{ a int }]() T { return T{a: 1} }
func bad[T ~int]() T             { return T{} } // ERROR invalid literal type

func use() {
	if h == (struct{ a, b int }{1, 2}) {
	}
	for _, v := range []L{{1}} {
		var x = v
		_ = x
		//  ^ type: L
	}
}
