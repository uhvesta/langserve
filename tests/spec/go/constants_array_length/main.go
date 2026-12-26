// Array types: the length is a non-negative constant representable as int.
package p

const n = 2.0

type A [n * 3]int
type B [1 << 2]byte
type C [-1]int // ERROR negative length
type D [1.5]int // ERROR truncated
type E [uint8(3)]int
type F ["a"]int // ERROR non-integer length

var v int = 3
var g [v]int // ERROR non-constant length
var a A = [6]int{}
var b [4]uint8 = B{}
var e [3]int = E{}
