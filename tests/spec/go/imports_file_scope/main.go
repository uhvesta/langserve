// Import declarations: an import is visible only in its own file.
package p

import "strings"

var a = strings.ToUpper("a")

func use() {
	var v = a
	_ = v
	//  ^ type: string
}
