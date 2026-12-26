// Composite literals: struct keys, order, and promoted field keys (Go 1.27).
package p

type Object struct{ name, color string }
type Point3D struct {
	Object
	x, y, z float64
}
type Ptr struct{ *Object }

var a = Point3D{}
var b = Point3D{name: "n", x: 1}
var c = Point3D{Object: Object{}, z: 2}
var d = Point3D{Object: Object{}, name: "n"} // ERROR name lies inside Object
var e = Point3D{x: 1, x: 2} // ERROR duplicate field
var f = Object{"a"} // ERROR too few values
var g = Object{"a", "b", "c"} // ERROR too many values
var h = Object{name: "a", "b"} // ERROR mixture
var i = Object{size: "a"} // ERROR unknown field
var j = Ptr{name: "a"} // ERROR embedded pointer traversed
var k = Ptr{Object: &Object{}}
var l = Object{name: 1} // ERROR 1 is not a string
