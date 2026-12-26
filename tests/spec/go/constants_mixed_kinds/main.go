// Constant expressions: the later kind wins between integer, rune, float and complex.
package p

const (
	i = 7 / 2
	r = 'a' + 1
	f = 7 / 2.0
	z = 1 + 2i
	q = 'a' * 1.5
	sh = 1.0 << 4
	cmp = 'a' < 98.5
)

func use() {
	a := i
	_ = a
	//  ^ type: int
	b := r
	_ = b
	//  ^ type: rune
	c := f
	_ = c
	//  ^ type: float64
	d := z
	_ = d
	//  ^ type: complex128
	e := q
	_ = e
	//  ^ type: float64
	g := sh
	_ = g
	//  ^ type: int
	h := cmp
	_ = h
	//  ^ type: bool
}

var x int = i + r
var y int = f * 2
var w int = f // ERROR 3.5 truncated
var v int = q // ERROR 145.5 truncated
var u float32 = z - 2i
var t float32 = z // ERROR imaginary part not zero
