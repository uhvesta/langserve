// Selectors: unexported names from another package neither conflict nor promote.
package p

import "example.com/c/lib"

type Mine struct{ val string }

type Both struct {
	lib.T
	Mine
}

func use(b Both) {
	v := b.val
	//     ^ def: 6
	_ = v
	//  ^ type: string
	b.Run()
	//^ def: lib/lib.go:6
}
