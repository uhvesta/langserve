// Operators: shift counts must be non-negative integers; signed counts are fine.
package p

var n int
var x = n << n
var y = n >> 2.0
var z = n << 1.5 // ERROR shift count must be integer
var w = n << -1 // ERROR negative shift count
var f float64
var g = f << 2 // ERROR shifted operand must be integer
var h = n << f // ERROR shift count must be integer
var i = uint8(1) << 9 // ERROR 512 overflows uint8
var j = n >> 1000

const k = int32(1) << 33 // ERROR overflows int32
const l = float64(2) >> 1 // ERROR typed float shifted
const m = 2.0 >> 1
