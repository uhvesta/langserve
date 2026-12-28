package base

type Client[T any] struct {
	inner     T
	sharedKey *int
	Open      bool
}
