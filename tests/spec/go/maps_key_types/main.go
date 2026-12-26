// Map types: keys must be comparable.
package p

type K struct{ a [2]any }
type F struct{ f func() }

var a map[K]int
var b map[F]int // ERROR invalid map key
var c map[[]int]int // ERROR invalid map key
var d map[map[int]int]int // ERROR invalid map key
var e map[any]int
var f map[func()]int // ERROR invalid map key

type G[P any] struct {
	m map[P]int // ERROR P is not comparable
}

type H[P comparable] struct{ m map[P]int }

var i H[int]

func use() {
	v, ok := i.m[1]
	_ = v
	//  ^ type: int
	_ = ok
	_ = i.m["x"] // ERROR string is not int
	for k := range e {
		var x = k
		_ = x
		//  ^ type: any
	}
}
