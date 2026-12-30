"""WSGI entry point for a private Hugging Face Docker Space."""
import json
import logging
import os
import re
from http import HTTPStatus

import torch
from orbital_lab.engine import PORTABLE
from orbital_lab.server import STATIC, WEB, ENDPOINTS, calculate

POLICY = ("default-src 'self'; object-src 'none'; base-uri 'none'; "
          "frame-ancestors 'self' https://huggingface.co; style-src 'self' 'unsafe-inline'")


def application(origin):
    if not PORTABLE:
        raise RuntimeError("Hosting requires a clean portable bundle")

    def app(env, start):
        def reply(status, body, kind='application/json'):
            start(f'{status} {HTTPStatus(status).phrase}', [
                ('Content-Type', kind), ('Content-Length', str(len(body))),
                ('Cache-Control', 'private, no-store'), ('Referrer-Policy', 'no-referrer'),
                ('X-Content-Type-Options', 'nosniff'), ('Content-Security-Policy', POLICY)])
            return [body]

        path = env['PATH_INFO']
        method = env['REQUEST_METHOD']
        if method in ('GET', 'HEAD'):
            if path == '/healthz':
                return reply(200, b'{"ok":true}')
            if path not in STATIC:
                return reply(404, b'{}')
            name, mime = STATIC[path]
            return reply(200, (WEB / name).read_bytes(), mime)
        if method != 'POST' or path not in ENDPOINTS:
            return reply(404, b'{}')
        if env.get('HTTP_ORIGIN') != origin:
            return reply(403, b'{"error":"Open the application from its Space URL."}')
        try:
            size = int(env.get('CONTENT_LENGTH') or 0)
            if not 0 < size <= 65536 or env.get('CONTENT_TYPE','').split(';')[0] != 'application/json':
                raise ValueError('Expected a small JSON object')
            result = calculate(path, json.loads(env['wsgi.input'].read(size)))
        except (TypeError, KeyError, ValueError, ArithmeticError, IndexError, RecursionError):
            return reply(400, b'{"error":"Invalid or unavailable scenario. Check inputs and catalogue age."}')
        except Exception:
            logging.exception('Odyssey computation failed')
            return reply(503, b'{"error":"Computation unavailable. Please retry."}')
        return reply(200, result, 'application/octet-stream' if path == '/live' else 'application/json')
    return app


def main():
    from waitress import serve
    host = (os.getenv('HF_SPACE_HOST') or os.environ['SPACE_HOST']).split(',')[0]
    if not re.fullmatch(r'[a-zA-Z0-9-]+\.hf\.space', host):
        raise RuntimeError('Expected a private Space hostname')
    torch.set_num_threads(1)
    serve(application('https://' + host), host='0.0.0.0', port=7860,
          threads=4, connection_limit=48, max_request_body_size=65536, channel_timeout=300)


if __name__ == '__main__':
    main()
