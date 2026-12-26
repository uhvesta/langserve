// Implementing an interface: exact signatures, unexported names, and embedded method sets.
package p

type R interface{ Read(p []byte) (int, error) }
type W interface{ Write(p []byte) (int, error) }
type RW interface {
	R
	W
}

type F struct{}

func (F) Read([]byte) (n int, err error) { return }
func (*F) Write([]byte) (int, error)     { return 0, nil }

type G struct{}

func (G) Read([]uint8) (int, any) { return 0, nil }

var a R = F{}
var b W = F{} // ERROR pointer receiver
var c RW = &F{}
var d RW = F{} // ERROR pointer receiver
var e R = G{} // ERROR wrong signature
var f R = c
var g RW = f // ERROR missing Write
var h any = c
var i = h.(RW)
var j = c.(W)
var k = f.(F)
var l = f.(int) // ERROR int cannot implement R
var m = f.(*G) // ERROR *G has wrong Read
