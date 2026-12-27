// Valid neighbors and documented repros for known out-of-scope Go 1.27.5
// internal/types/testdata checks (cycles5.go:166, issue70417.go:55, labels.go:44,160).
package p

// issue70417.go:55 valid setup; defining methods on C2 is invalid in Go,
// currently not flagged because C1[int] is erased to *S before receiver check:
//   func (C2) m() {}
type S struct{}
type C0 = S
type C1[P any] = C0
type C2 = *C1[int]

func UseC2(c C2) *S {
	return c
	//     ^ type: C2
}

// cycles5.go:166 invalid Go, currently not flagged (tracking c.cur inside func
// signatures risks false cycles on body references):
//   var arr = f()
//   func f() [len(arr)]int
func ValidArrayLen() [2]int {
	var arr [2]int
	return arr
	//     ^ type: [2]int
}
