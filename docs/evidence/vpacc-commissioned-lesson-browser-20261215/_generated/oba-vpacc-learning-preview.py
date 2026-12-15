from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
class Preview(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory='/tmp/oba-vpacc-learning-test-fix-20261215/web/dist',**kwargs)
    def do_GET(self):
        if self.path.startswith('/mounted/'):
            self.path=self.path[len('/mounted'):]
        super().do_GET()
ThreadingHTTPServer(('127.0.0.1',4259),Preview).serve_forever()
