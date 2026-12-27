# try/except ImportError falls back to the import that exists
try:
    from _nonexistent_mod_xyz import HTTPServer
except ImportError:
    from http.server import HTTPServer

try:
    from http.server import SimpleHTTPRequestHandler
except ImportError:
    from _nonexistent_mod_xyz import SimpleHTTPRequestHandler

try:
    import _nonexistent_json_xyz as myjson
except ImportError:
    import json as myjson

d = myjson.dumps({})
print(HTTPServer, SimpleHTTPRequestHandler, d)
                                           #^ type: str
