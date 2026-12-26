// Semicolons: a list broken over lines needs a trailing comma.
package p

var a = []int{
	1,
	2 // ERROR missing comma
}
