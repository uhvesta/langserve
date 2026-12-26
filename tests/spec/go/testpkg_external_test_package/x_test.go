// External test package.
package p_test

import (
	"testing"

	"example.com/c"
)

func TestNew(t *testing.T) {
	v := p.New()
	//     ^ def: main.go:6
	_ = v
	//  ^ type: p.T
	_ = v.Pub
	_ = v.priv // ERROR unexported
	_ = p.Secret
	_ = p.secret // ERROR unexported
}
