// Build constraints: excluded files and foreign-OS file names take no part in the package.
package p

var a = platform
var b = only // ERROR defined only in an excluded file

func use() {
	v := a
	_ = v
	//  ^ type: string
}
