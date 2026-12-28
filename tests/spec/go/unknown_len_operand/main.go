// `len` and `cap` of something not known may be constant: it may be an array.
package p

var g Gone // ERROR undefined: Gone

const n = len(g.Name)

var a [len(g.Name)]byte
var b [cap(g)]byte
var c = [len(g) + 1]int{}

var s []int

var d [len(s)]byte    // ERROR a slice has no constant length
const m = cap(s)      // ERROR a slice has no constant capacity
var e string = len(s) // ERROR int is not string
