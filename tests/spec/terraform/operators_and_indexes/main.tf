variable "l" { type = list(string) }
variable "o" { type = object({ a = string, n = list(object({ z = bool })) }) }
variable "s" { type = string }
variable "any" {}
locals {
  a = var.l + 1 # ERROR a list
  b = !var.l    # ERROR a list
  c = "a" + 1   # ERROR no number
  d = "1" + 1
  e = var.o.b          # ERROR no such attribute
  f = var.o["b"]       # ERROR no such attribute
  g = var.l.x          # ERROR a list
  h = var.l["a"]       # ERROR no number
  i = [1, 2][2]        # ERROR two elements
  j = var.s.x          # ERROR a string
  k = toset(var.l)[0]  # ERROR a set
  m = var.o.n[0].z
  #              ^ type: bool
  n = var.o.n[*].z
  p = local.n
  #         ^ type: list(bool)
  q = var.o.n[0].y     # ERROR no such attribute
  r = true ? "a" : [1] # ERROR a string and a list
  s = var.s != "" ? var.s : null
  t = 5 ? 1 : 2   # ERROR no bool
  u = "x${var.l}" # ERROR a list in a string
  v = "x${var.any}"
  w = var.any.a.b[0]["c"]
  x = var.any && 5 > 3
  y = [for x in var.s : x] # ERROR a string
  z = -"x"                 # ERROR no number
}
