import gettext

gettext.install("app", names=["ngettext"])


def f(n: int) -> str:
    return _("one") if n == 1 else ngettext("one", "many", n)
