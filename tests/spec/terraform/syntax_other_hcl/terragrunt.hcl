include "root" { path = find_in_parent_folders() }
inputs = merge(local.x, { a = dependency.vpc.outputs.id })
terraform {
  source = "git::https://example.com/x.git?ref=v1"
}
bad = = 1 # ERROR no value
