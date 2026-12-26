locals {
  a = local.b                    # ERROR a needs b, which needs a
  b = [for x in ["c"] : local.a] # ERROR b needs a, which needs b
  c = 1
  d = local.c
  e = local.d
}
