// Representability: floating-point constants round, but must not overflow; integers must be exact.
package p

var a float32 = 1<<24 + 1
var b float32 = 3.4e38
var c float32 = 3.5e38 // ERROR overflows float32
var d float64 = 1e400 // ERROR overflows float64
var e float64 = -1e-1000
var f int = 1e3
var g int = 1e-1 // ERROR truncated
var h uint = -0.0
var i byte = 42.0
var j rune = 'x' + 1.0
var k complex64 = 1e39 // ERROR overflows complex64
var l int = 2.5 * 2
var m int = 1e100 / 1e98
