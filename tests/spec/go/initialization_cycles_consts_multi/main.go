// Constants and several variables of one initialiser that need themselves.
package p

const self = self // ERROR initialization cycle

const (
	a = b
	b = c // ERROR initialization cycle for b
	c = d
	d = b
)

var x, y = two() // ERROR initialization cycle for y
var z = y

func two() (int, int) { return three(), 0 }
func three() int      { return z }

var size [len(size)]int // ERROR initialization cycle

// Each of these needs only what stands beside it.
var p, q = 1, p
