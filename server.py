#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Grand Luxury Tree v17.6 红粉版 - 静态服务器

比 python -m http.server 多做两件事：
  1) gzip 压缩：运行时资源 18.1MB -> 8.5MB (-53%)
     .wasm 8.69MB -> 2.67MB，.task 7.82MB -> 5.83MB
  2) 正确的 MIME：.mjs -> text/javascript，.wasm -> application/wasm
     （ES module 和 WASM 加载都依赖它）

用法：
    python server.py [端口] [绑定地址]
    python server.py 8123 0.0.0.0
"""
import gzip
import io
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

EXTRA_MIME = {
    '.mjs':   'text/javascript',
    '.js':    'text/javascript',
    '.wasm':  'application/wasm',
    '.woff2': 'font/woff2',
    '.task':  'application/octet-stream',
    '.map':   'application/json',
}

COMPRESSIBLE = ('.html', '.js', '.mjs', '.css', '.json', '.svg', '.wasm',
                '.task', '.woff2', '.txt', '.map', '.ico')


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, **EXTRA_MIME}
    protocol_version = 'HTTP/1.1'
    server_version = 'TreeStatic/1.0'

    def _serve_file(self, fs_path):
        try:
            with open(fs_path, 'rb') as f:
                data = f.read()
        except OSError:
            self.send_error(404, 'File not found')
            return

        ctype = self.guess_type(fs_path)
        ext = os.path.splitext(fs_path)[1].lower()
        extra = {}

        accept = (self.headers.get('Accept-Encoding') or '').lower()
        if ext in COMPRESSIBLE and 'gzip' in accept and len(data) > 1024:
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=6, mtime=0) as gz:
                gz.write(data)
            data = buf.getvalue()
            extra['Content-Encoding'] = 'gzip'
            extra['Vary'] = 'Accept-Encoding'

        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        if ext in ('.html', '.js', '.mjs'):
            self.send_header('Cache-Control', 'no-cache')
        else:
            self.send_header('Cache-Control', 'public, max-age=604800')
        for k, v in extra.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def do_GET(self):
        path = self.path.split('?', 1)[0].split('#', 1)[0]
        fs_path = self.translate_path(path)
        if os.path.isfile(fs_path):
            self._serve_file(fs_path)
            return
        super().do_GET()

    def do_HEAD(self):
        self.do_GET()

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
    bind = sys.argv[2] if len(sys.argv) > 2 else '0.0.0.0'
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    httpd = ThreadingHTTPServer((bind, port), Handler)
    print('Grand Luxury Tree 红粉版 - 静态服务器')
    print('  本机   : http://127.0.0.1:%d/' % port)
    print('  局域网 : http://<本机IP>:%d/' % port)
    print('  gzip   : 已启用（运行时资源 18.1MB -> 8.5MB）')
    print('  Ctrl+C 停止')
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\n已停止')
        httpd.server_close()


if __name__ == '__main__':
    main()
