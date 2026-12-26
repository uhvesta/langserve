// Package unsafe: Sizeof and friends are constants for types of constant size.
package p

import "unsafe"

type S struct {
	a byte
	b int64
}

var s S

const size = unsafe.Sizeof(s)
const off = unsafe.Offsetof(s.b)

var a [size]byte = [16]byte{}
var b [off]byte = [8]byte{}
var c int = size // ERROR uintptr is not int
var d uintptr = unsafe.Alignof(s)

func g[T any](v T) {
	const n = unsafe.Sizeof(v) // ERROR variable size
}

func use(p *int) {
	u := unsafe.Pointer(p)
	_ = u
	//  ^ type: unsafe.Pointer
	f := (*float64)(u)
	_ = f
	//  ^ type: *float64
	_ = *u // ERROR cannot dereference unsafe.Pointer
	_ = uintptr(p) // ERROR pointer to uintptr needs unsafe.Pointer
	_ = uintptr(u)
	_ = unsafe.String((*byte)(u), 2)
	_ = unsafe.Slice(p, -1) // ERROR negative
}
