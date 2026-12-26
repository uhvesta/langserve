// Manipulating complex numbers: component types correspond.
package p

var f32 float32
var f64 float64
var c64 complex64

var a = complex(f32, 1)
var b = complex(f64, f64)
var c = complex(f32, f64) // ERROR mismatched float types
var d = real(c64)
var e = imag(b)
var g = real(f64) // ERROR not complex
const h = imag(2i)
var i [int(h)]int = [2]int{}
var j int = complex(1, 0)

func use() {
	x := a
	_ = x
	//  ^ type: complex64
	y := d
	_ = y
	//  ^ type: float32
	z := real(1)
	_ = z
	//  ^ type: float64
}
