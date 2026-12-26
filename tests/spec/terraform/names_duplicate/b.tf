variable "x" {} # ERROR declared in a.tf
locals {
  y = 2 # ERROR declared in a.tf
}
output "z" { value = 1 }         # ERROR declared in a.tf
resource "terraform_data" "r" {} # ERROR declared in a.tf
module "m" { source = "./m" }    # ERROR declared in a.tf
