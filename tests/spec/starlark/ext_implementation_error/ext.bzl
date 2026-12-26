# Module extensions: the implementation fails.
def _impl(mctx):
    first = mctx.modules[0]
    first.tags.nothing  # ERROR no such tag class

boom = module_extension(implementation = _impl)
