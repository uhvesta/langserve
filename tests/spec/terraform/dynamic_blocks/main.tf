variable "rules" { type = list(object({ port = number })) }
resource "aws_security_group" "a" {
  dynamic "ingress" {
    for_each = var.rules
    content {
      from_port = ingress.value.port
      #                         ^ type: number
      to_port = ingress.value.prt # ERROR no such attribute
      self    = ingress.key
    }
  }
  dynamic "egress" {
    for_each = var.rules
    iterator = it
    content {
      from_port = it.value.port
      #           ^ def: 14
      to_port = egress.value.port # ERROR the iterator has another name
    }
  }
}
