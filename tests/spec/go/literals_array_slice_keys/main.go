// Array and slice literals: constant keys, implicit indexes, bounds and duplicates.
package p

const k = 3

var a = [...]int{k: 1, 2, 0: 5}
var b [5]int = a
var c = [3]int{1, 2, 3, 4} // ERROR index out of range
var d = []int{1, 0: 2} // ERROR duplicate index
var e = []int{-1: 2} // ERROR negative index
var n int
var f = []int{n: 2} // ERROR non-constant index
var g = []int{1.0: 2, 'a': 3}
var h = [...]string{5: "a", "b"}
var i [7]string = h
var j = []byte{256} // ERROR overflows byte
var l = [2]int{2: 0} // ERROR index out of range
