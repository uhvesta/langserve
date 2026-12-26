// Operators: both operands of a binary operator must have identical types.
package p

type M int

func use(a int, b int32, c M, d rune, e uint8, f byte, g float64) {
	_ = a + int(b)
	_ = a + b // ERROR int and int32
	_ = b + d
	_ = e + f
	_ = c + a // ERROR M and int
	_ = c + 1
	_ = a * g // ERROR int and float64
	_ = a * 2.0
	_ = a * 2.5 // ERROR truncated
	_ = g % 2 // ERROR % on float
	_ = e & 0xff
	_ = e | 0x100 // ERROR overflows uint8
	_ = -e
	var v = b + d
	_ = v
	//  ^ type: int32
	var w = e + f
	_ = w
	//  ^ type: uint8
}
