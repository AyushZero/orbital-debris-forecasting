import io
from unittest.mock import patch
import pytest
from orbital_lab import hosted


def test_excludes_archive():
    with patch.object(hosted, 'PORTABLE', False), pytest.raises(RuntimeError):
        hosted.application('https://demo.hf.space')


def test_hosted_routes():
    origin = 'https://demo.hf.space'
    with patch.object(hosted, 'PORTABLE', True):
        app = hosted.application(origin)

    def call(path, method='GET', body=b'', site=origin):
        response = []
        environ = dict(PATH_INFO=path, REQUEST_METHOD=method, HTTP_ORIGIN=site,
                       CONTENT_TYPE='application/json', CONTENT_LENGTH=str(len(body)))
        environ['wsgi.input'] = io.BytesIO(body)
        result = app(environ, lambda code, headers: response.append(int(code[:3])))
        return response[0], result[0]

    assert call('/healthz')[0] == call('/')[0] == 200
    for path in ('/.env','/results/odyssey-live/latest.json','/../requirements.txt','/server.py'):
        assert call(path)[0] == 404
    assert call('/run','POST',b'{}','https://other.hf.space')[0] == 403
    assert call('/run','POST',b'a'*4097)[0] == 400
    assert call('/run','POST',b'[]')[0] == 400
    assert call('/run','POST',b'{"mode":"fleet","count":8,"hours":1}')[0] == 200
