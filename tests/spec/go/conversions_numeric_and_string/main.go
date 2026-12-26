// Conversions: constants must be representable, variables convert freely between numeric types.
package p

type Code int
type Text string

var n = -1
var f = 1.5
var ch byte = 'a'
var r rune = 'b'

var a = uint8(n)
var b = int(f)
var c = uint8(-1) // ERROR -1 overflows uint8
var d = int(1.5) // ERROR truncated
var e = Code(2.0)
var g = string(ch)
var h = Text(r)
var i = string('x')
var j = Text([]byte("hi"))
var k = []rune(Text("hi"))
var l = []Code("hi") // ERROR cannot convert string to []Code
var m = string([]Code{}) // ERROR cannot convert
var o = float32(Code(3))
var q = int("3") // ERROR cannot convert
var s = bool(1) // ERROR cannot convert
var t = string(1.5) // ERROR cannot convert
