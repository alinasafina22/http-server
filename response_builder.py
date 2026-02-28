from status_codes import StatusCode

class HttpResponse:
    def __init__(self, status_code: StatusCode, headers: dict | None = None, body: bytes | None = None):
        self.status_code = status_code
        self.headers = headers or {}
        self.body = body

    def response(self, include_body: bool = True):
        status = f"HTTP/1.1 {self.status_code[0]} {self.status_code[1]}\r\n"
        if self.body:
            self.headers["Content-Length"] = len(self.body)

        headers = ""
        for k, v in self.headers.items():
            headers += f"{k}: {v}\r\n"

        response = (status + headers + "\r\n").encode()

        if include_body and self.body:
            response += self.body

        return response