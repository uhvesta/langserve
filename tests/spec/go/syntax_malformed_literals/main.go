// Numbers and characters the scanner refuses.
package p

var a = 0b12   // ERROR invalid digit '2' in binary literal
var b = 0x     // ERROR hexadecimal literal has no digits
var c = 1__0   // ERROR '_' must separate successive digits
var d = 1e     // ERROR exponent has no digits
var e = 'ab'   // ERROR more than one character in rune literal
var f = 1_000 + 0x_1p-2 + 0b1_0 + 0o17
var g = "\q"   // ERROR unknown escape
var h = 089    // ERROR invalid digit '8' in octal literal
var i = 089.5
var j = []float64{2., .08, .09e1}
