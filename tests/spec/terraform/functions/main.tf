variable "l" { type = list(string) }
variable "m" { type = map(number) }
locals {
  a  = upper()                 # ERROR one argument
  b  = upper("a", "b")         # ERROR one argument
  c  = upper(var.l)            # ERROR a list
  d  = length(5)               # ERROR a number has no length
  e  = keys(var.l)             # ERROR a list
  f  = tostring([1])           # ERROR a list
  g  = tonumber("x")           # ERROR no number
  h  = join(",", "a")          # ERROR a string
  i  = concat("a", [1])        # ERROR a string
  j  = max()                   # ERROR at least one
  k  = lookup({ a = 1 }, "b")  # ERROR no such attribute
  n  = merge([1], { a = 1 })   # ERROR a list
  l1 = merge(var.m, { a = 1 }).a
  l2 = concat(var.l, ["a"])[0]
  l3 = max([1, 2]...)
  l4 = try(var.l.x, "fine")
  l5 = can(var.l + 1)
  l6 = coalesce(null, "a")
  l7 = provider::aws::arn_parse("x").region
  l8 = lookup(var.m, "x", 1)
  l9 = toset(var.l)
  m1 = local.l9
  #          ^ type: set(string)
  m2 = formatlist("%s", var.l)
  m3 = zipmap(var.l, var.l)
  m4 = local.m3
  #          ^ type: map(string)
  m5 = flatten([var.l, ["a"]])
  m6 = local.m5
  #          ^ type: list(string)
}
