// What `import .` brings, and when it is used.
package p

import (
	. "os"
	_os "os"
	. "strings" // ERROR "strings" imported and not used
	. "unsafe"
)

const Pi = 3

var f *_os.File
var g *File = f
var n = Sizeof(g)
