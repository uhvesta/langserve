// A type whose length depends on its own size is never worked out, however it gets there.
package p

import "unsafe"

func f() T1

type T1 [unsafe.Sizeof(f())]int // ERROR invalid recursive type

func g() *T2

type T2 [unsafe.Sizeof(*g())]int // ERROR invalid recursive type

func h() <-chan T3

type T3 [unsafe.Sizeof(<-h())]int // ERROR invalid recursive type

type S struct { // ERROR invalid recursive type
	_ [unsafe.Sizeof(s)]byte
}

var s S

type A [unsafe.Sizeof(B{})]byte // ERROR invalid recursive type

type B struct{ a A }

type L [len(l)]int // ERROR invalid recursive type

var l = list()

func list() L

type P [unsafe.Sizeof(&p)]byte // ERROR invalid recursive type

var p P

// The size of a pointer is known without what it points to.
type Q struct {
	next *Q
	pad  [unsafe.Sizeof((*Q)(nil))]byte
}

func g2() [unsafe.Sizeof(x2)]int

var x2 = g2
