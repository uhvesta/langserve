// For statements: the post statement cannot declare variables.
package p

func use() {
	for i := 0; i < 3; j := 1 { // ERROR cannot declare in post statement
		_ = i
	}
}
