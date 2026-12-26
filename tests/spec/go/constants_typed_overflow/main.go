// Constants: every intermediate of a typed constant expression must be representable.
package p

type Small uint8

const max Small = 255
const one Small = 1

var a = max - one
var b = max + one // ERROR 256 overflows Small
var c = -one // ERROR -1 overflows Small
var d = ^one
var e Small = ^1 // ERROR -2 overflows Small
var f Small = 255 &^ 1
var g int8 = ^127
var h = max * 2 / 2 // ERROR intermediate 510 overflows
var i = max / 2 * 2
var j Small = 300 - 100
var k = Small(300 - 45)
var l = Small(300) - 100 // ERROR 300 overflows Small
