variable "region" { type = string }
locals {
  zone = "${var.region}a"
  #             ^ def: 1
  bad1 = var.regoin             # ERROR no such variable
  bad2 = local.zome             # ERROR no such local value
  bad3 = module.net.id          # ERROR no such module call
  bad4 = terraform_data.nope.id # ERROR no such resource
  bad5 = data.aws_ami.nope.id   # ERROR no such data source
  bad6 = try(var.nope, 1)       # ERROR `try` does not excuse an undeclared name
  bad7 = foo                    # ERROR a bare word is no value
  bad8 = var                    # ERROR needs a name
  bad9 = path.here              # ERROR path has no such attribute
  badA = each.key               # ERROR not in a block with for_each
  badB = count.index            # ERROR not in a block with count
  badC = nosuch(1)              # ERROR no such function
  good = "${local.zone} ${path.module} ${terraform.workspace}"
  #               ^ def: 3
}
output "zone" { value = local.zone }
#                             ^ type: string
