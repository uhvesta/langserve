// Arithmetic operators: a constant divisor must not be zero; a variable one may be.
package p

const zero = 0

var n int
var x = n / 1
var y = 1 / n
var z = n / zero // ERROR division by zero
var r = n % (1 - 1) // ERROR division by zero
var f = 1.5 / 0.0 // ERROR division by zero
var fv float64
var ok = fv / 2
var inf = fv / zero

func use() {
	n /= zero // ERROR division by zero
	n %= 2
}
