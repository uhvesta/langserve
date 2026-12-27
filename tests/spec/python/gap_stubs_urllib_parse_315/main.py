# Python 3.15 typeshed: urllib.parse ParseResult/SplitResult generic defaults & missing_as_none
import urllib.parse

p = urllib.parse.urlparse("https://example.com")
print(p)
#     ^ type: ParseResult[str]
s = urllib.parse.urlsplit("https://example.com")
print(s)
#     ^ type: SplitResult[str]
pn = urllib.parse.urlparse("https://example.com", missing_as_none=True)
print(pn)
#     ^ type: ParseResult[str | None]
sn = urllib.parse.urlsplit("https://example.com", missing_as_none=True)
print(sn)
#     ^ type: SplitResult[str | None]
