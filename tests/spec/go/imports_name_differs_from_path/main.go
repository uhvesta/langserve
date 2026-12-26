// Import declarations: the default name comes from the package clause, not the path.
package p

import "example.com/c/go-utils"

var a = util.Max

func use() {
	v := a
	_ = v
	//  ^ type: int
	_ = utils.Max // ERROR undefined utils
}
