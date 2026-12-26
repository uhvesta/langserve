# Extensions: one generated repository refers to two others by apparent name.
def _base(rctx):
    rctx.file("BUILD", "exports_files(['orig.txt'])\n")

def _user(rctx):
    rctx.file("BUILD", "filegroup(name = 'ref', srcs = ['@base//:data.txt', '@also//:data.txt'], visibility = ['//visibility:public'])\n")

base_repo = repository_rule(implementation = _base)
user_repo = repository_rule(implementation = _user)

def _impl(mctx):
    base_repo(name = "base")
    user_repo(name = "user")

pair = module_extension(implementation = _impl)
