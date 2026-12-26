// Assignment operations: one operand each side, types as for the binary operator.
package p

type Celsius float64

func use() {
	var t Celsius
	var f float64 = 1
	t += 1
	t *= t
	t += f // ERROR mismatched types
	t %= 2 // ERROR operator not defined
	s := "a"
	s += "b"
	s -= "c" // ERROR operator not defined
	s++ // ERROR not numeric
	b := true
	b += true // ERROR operator not defined
	var u uint8
	u += 256 // ERROR overflows uint8
	u -= 1
	u <<= 10
	u &^= 3
	x, y := 1, 2
	_, _, _, _ = t, s, b, u
	_, _ = x, y
}
