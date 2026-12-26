// Qualified identifiers: an unknown name in an imported package.
package p

import (
	"example.com/c/lib"
	"strings"
)

var a = lib.Missing // ERROR undefined
var b = strings.Nothing("") // ERROR undefined
var c = lib.Here
