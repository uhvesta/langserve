// Build constraints: excluded files and foreign-OS file names take no part in the package.
// What only a file behind a tag of its own declares, as `only` in off.go, is an error to the compiler
// but is not reported: the project may well be built with that tag. So nothing here uses it.
package p

var a = platform

func use() {
	v := a
	_ = v
	//  ^ type: string
}
