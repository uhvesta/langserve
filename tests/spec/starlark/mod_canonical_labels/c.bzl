# Label values: what an apparent name resolves to.
def check():
    a = Label("@common//:common")
#   ^ type: Label
    r = a.repo_name
#   ^ type: string
    if r != "common+" or Label("@@common+//:common") != a:
        fail(r)
