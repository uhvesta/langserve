// Appending and copying, clear and deletion of map elements.
package p

type Bytes []byte
type K string

var b Bytes
var s []any
var m map[K]int
var str = "x"

func use() {
	b = append(b, str...)
	b = append(b, 'a', 2)
	b = append(b, 256) // ERROR overflows byte
	b = append(b, str) // ERROR string is not byte
	s = append(s, 1, "a", b)
	s = append(s, b...) // ERROR []byte is not []any
	var n int = copy(b, str)
	_ = n
	copy(s, b) // ERROR different element types
	delete(m, "a")
	var k string
	delete(m, k) // ERROR string is not K
	clear(m)
	clear(b)
	clear(k) // ERROR clear of string
	append(s, 1) // ERROR result unused
	x := append([]byte(nil), b...)
	_ = x
	//  ^ type: []byte
	y := append(b, x...)
	_ = y
	//  ^ type: Bytes
}
