output "id" { value = "${var.name}-id" }
output "info" { value = { name = var.name, n = length(var.sizes) } }
