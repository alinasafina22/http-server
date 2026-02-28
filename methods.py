from response_builder import HttpResponse
from status_codes import StatusCode


body = b"success"
path_whitelist = ["/index.html", "/hello"]

class HttpMethods:
    def __init__(self, path):
        self.path = path

    def get(self):
        if self.path not in path_whitelist:
            response = HttpResponse(status_code=StatusCode.NOT_FOUND)
        else:
            response = HttpResponse(status_code=StatusCode.OK, body=body)

        return response.response()


    def head(self):
        if self.path not in path_whitelist:
            response = HttpResponse(status_code=StatusCode.NOT_FOUND)
        else:
            response = HttpResponse(status_code=StatusCode.OK, body=body)

        return response.response(include_body=False)
