// Import declarations: a local can hide a package name, and the import may then be unused.
package p

import "strings"

type S struct{ ToUpper int }

func use() {
	{
		strings := S{}
		n := strings.ToUpper
		_ = n
		//  ^ type: int
	}
	_ = strings.Repeat("a", 2)
}

func bad() {
	strings := 1
	_ = strings.Repeat("a", 2) // ERROR int has no Repeat
}
