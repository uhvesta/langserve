module "good" {
  source = "./net"
  #          ^ def: net/main.tf:1
  name = "a"
  # ^ def: net/vars.tf:1
  sizes = ["1", 2]
  tags  = { a = 1 }
  who   = { name = "x" }
}
module "missing" { # ERROR needs name and sizes
  source = "./net"
}
module "unknown" {
  source = "./net"
  name   = "a"
  sizes  = []
  sises  = [] # ERROR no such variable
}
module "types" {
  source = "./net"
  name   = ["a"]        # ERROR a list where a string goes
  sizes  = [1, "x"]     # ERROR "x" is no number
  tags   = "t"          # ERROR a string where a map goes
  who    = { nam = "x" } # ERROR name is missing
}
module "many" {
  for_each = toset(["a"])
  source   = "./net"
  name     = each.key
  #               ^ type: string
  sizes = []
}
module "count" {
  count  = 2
  source = "./net"
  name   = "n${count.index}"
  sizes  = []
}
module "nowhere" {
  source = "./nowhere" # ERROR no such directory
}
output "a" { value = module.good.id }
#                                ^ def: net/main.tf:1
output "b" { value = module.good.idd } # ERROR no such output
output "c" { value = module.many["a"].id }
output "d" { value = module.many.a.id }
output "k" { value = module.many.a.idd } # ERROR no such output
output "e" { value = module.count[0].id }
output "f" { value = module.count.id } # ERROR a list of modules
output "g" { value = module.count[*].id }
output "h" { value = module.good.info.name }
#                                     ^ type: string
output "i" { value = module.good.info.nam } # ERROR no such attribute
output "j" { value = [for k, m in module.many : m.id] }
