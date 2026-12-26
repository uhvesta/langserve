// If statements: an assignment is a statement and has no value.
package p

func use(n int) {
	if n = 1 { // ERROR assignment used as condition
	}
}
