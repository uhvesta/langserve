// For statements with range clause: integer ranges give the value the type of the bound.
package p

type N int8

func use(n N, u uint) {
	for i := range n {
		var x = i
		_ = x
		//  ^ type: N
	}
	for i := range u {
		var x = i
		_ = x
		//  ^ type: uint
	}
	for i := range 'a' {
		var x = i
		_ = x
		//  ^ type: rune
	}
	for range 3.0 { // ERROR cannot range over float constant
	}
	var v uint8
	for v = range 255 {
	}
	for v = range 256 { // ERROR overflows uint8
	}
	for v = range u { // ERROR uint is not uint8
	}
	var f float64
	for f = range 10 { // ERROR non-integer iteration variable
	}
	for i, j := range 10 { // ERROR one iteration variable
		_, _ = i, j
	}
	_, _ = v, f
}
