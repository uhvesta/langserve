// Type parameter declarations: a trailing comma makes a pointer constraint unambiguous.
package p

type C int

type A[P *C,] struct{ p P }
type B[P interface{ *C }] struct{ p P }

const N = 2

type D [N * 3]int

var x A[*C]
var y B[*C]
var z D = [6]int{}

func use() {
	v := x.p
	_ = v
	//  ^ type: *C
}
