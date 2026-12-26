// Declarations: constants and types may not refer to themselves.
package p

const a = b // ERROR initialization cycle
const b = a

type T T // ERROR invalid recursive type
type A = []A // ERROR alias refers to itself
type S []S
type F func(F) F
type M map[string]M
type P *P

const n = len([n]int{}) // ERROR cycle
