// Build constraints: excluded files and foreign-OS file names take no part in the package.
package p

var a = platform
var b = only // nothing is said: a build with the tag has it

func use() {
	v := a
	_ = v
	//  ^ type: string
}
