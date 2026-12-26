variable "x" {}
locals { y = 1 }
output "z" { value = var.x }
resource "terraform_data" "r" {}
module "m" { source = "./m" }
