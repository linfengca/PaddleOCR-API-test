"""
OCR 代理服务器
运行方式: python ocr-server.py
然后在浏览器打开: http://localhost:8080
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import base64
import urllib.request
import urllib.error
import ssl

API_URL = "https://xel7n9q033k6a1la.aistudio-app.com/layout-parsing"
TOKEN = "8c42299045cf4af14eb18a2d4aac5c866876ab24"

class OCRHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory='/Users/admin/Documents', **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/api/ocr':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode('utf-8'))

                payload = {
                    "file": data.get("file"),
                    "fileType": data.get("fileType", 1),
                    "useDocOrientationClassify": False,
                    "useDocUnwarping": False,
                    "useChartRecognition": False
                }

                headers = {
                    "Authorization": f"token {TOKEN}",
                    "Content-Type": "application/json"
                }

                req = urllib.request.Request(
                    API_URL,
                    data=json.dumps(payload).encode('utf-8'),
                    headers=headers,
                    method='POST'
                )

                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

                with urllib.request.urlopen(req, timeout=120, context=ssl_context) as response:
                    result = response.read().decode('utf-8')

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(result.encode('utf-8'))

            except urllib.error.HTTPError as e:
                self.send_response(e.code)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                error_body = e.read().decode('utf-8') if e.fp else str(e)
                self.wfile.write(json.dumps({"error": error_body}).encode('utf-8'))

            except Exception as e:
                import traceback
                traceback.print_exc()
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    port = 8080
    server = HTTPServer(('localhost', port), OCRHandler)
    print(f"OCR 代理服务器已启动")
    print(f"请在浏览器打开: http://localhost:{port}/ocr-tool.html")
    print("按 Ctrl+C 停止服务器")
    server.serve_forever()
