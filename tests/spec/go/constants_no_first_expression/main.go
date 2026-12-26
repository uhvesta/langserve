// Constant declarations: the first spec needs an expression; var values are not constant.
package p

var v = 1

const (
	a // ERROR missing init expression
)

const b = v // ERROR not constant
const c [2]int = [2]int{} // ERROR invalid constant type
const d = nil // ERROR nil is not constant
const e, f = 1 // ERROR missing value
const g = 1, 2 // ERROR extra value
