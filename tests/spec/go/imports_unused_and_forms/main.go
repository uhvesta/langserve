// Import declarations: every import must be used; blank imports need not be.
package p

import (
	"bufio" // ERROR imported and not used
	m "math"
	. "strings"
	_ "os"
	"fmt" // ERROR imported and not used
	str "strconv" // ERROR imported and not used
)

var a = m.Pi
var b = ToUpper("x")

func use() {
	v := Fields("a b")
	_ = v
	//  ^ type: []string
	w := a
	_ = w
	//  ^ type: float64
	_ = math.E // ERROR math is renamed to m
}
