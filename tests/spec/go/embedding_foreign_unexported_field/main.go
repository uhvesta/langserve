// An unexported field of another package's struct has another name than a method here.
package p

import "example.com/c/base"

type Client base.Client[string]

func (c *Client) sharedKey() *int { return nil }
func (c *Client) inner() string   { return "" }
func (c *Client) Open()           {} // ERROR field and method with the same name

var key *int = new(Client).sharedKey()
var text string = new(Client).inner()

type own struct{ sharedKey int }
type mine own

func (m mine) sharedKey() {} // ERROR field and method with the same name
