variable "m" { type = map(object({ n = number, on = optional(bool) })) }
locals {
  a = [for k, v in var.m : v.n]
  #                        ^ type: object({n = number, on = optional(bool)})
  b = { for k, v in var.m : k => v.n if v.on }
  c = local.b
  #         ^ type: map(number)
  d = { for k, v in var.m : v.n => k... }
  e = local.d["a"][0]
  #         ^ type: map(list(string))
  f = [for k, v in var.m : v.x]   # ERROR no such attribute
  g = [for v in var.m : v.n] == v # ERROR v is out of scope
  h = "%{for x in [1, 2]}${x}%{endfor}"
  #                        ^ def: 13
}
