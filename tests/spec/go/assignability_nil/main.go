// Assignability: nil goes to pointer, func, slice, map, channel and interface types only.
package p

import "unsafe"

type S struct{}
type E error

var a *S = nil
var b func() = nil
var c []int = nil
var d map[int]int = nil
var e chan int = nil
var f any = nil
var g E = nil
var h unsafe.Pointer = nil
var i S = nil // ERROR nil to struct
var j int = nil // ERROR nil to int
var k [1]*int = nil // ERROR nil to array
var l string = nil // ERROR nil to string
var m = nil // ERROR untyped nil

func use() {
	n := nil // ERROR untyped nil
	_ = n
	_ = nil // ERROR untyped nil
	_ = a == nil
	_ = i == nil // ERROR mismatched
	_ = nil == nil // ERROR operator not defined on nil
}
