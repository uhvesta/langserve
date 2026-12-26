// Compiled into package lib by the rule that embeds it.
package lib

import "testing"

func TestFlip(t *testing.T) {
	k := key{"a", "b"}
	_ = k
	//  ^ type: key
	if k.flip().from != "b" {
		t.Fatal(k)
	}
	_ = k.gone // ERROR k.gone undefined
}
