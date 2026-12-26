// Struct types: embedding *T promotes pointer methods to the value, embedding T only to the pointer.
package p

type T struct{}

func (T) Val()  {}
func (*T) Ptr() {}

type ByValue struct{ T }
type ByPointer struct{ *T }

type V interface{ Val() }
type P interface{ Ptr() }

var bv ByValue
var bp ByPointer

var a V = bv
var b P = bv // ERROR Ptr needs *ByValue
var c P = &bv
var d V = bp
var e P = bp
var f P = &bp

func get() ByValue { return bv }
func gp() ByPointer { return bp }

func use() {
	bv.Ptr()
	get().Ptr() // ERROR not addressable
	gp().Ptr()
	g := ByValue.Val
	_ = g
	//  ^ type: func(ByValue)
	h := (*ByValue).Ptr
	_ = h
	//  ^ type: func(*ByValue)
	_ = ByValue.Ptr // ERROR pointer method
	_ = ByPointer.Ptr
}
