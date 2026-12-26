package x

import (
	"testing"

	"google.golang.org/protobuf/proto"
)

func TestA(t *testing.T) {
	for _, c := range []struct {
		in, want proto.Message
		n        int
	}{
		{nil, nil, 1},
		{in: nil, want: nil},
	} {
		_ = c
	}
	_ = []proto.Message{nil}
}
