#!/usr/bin/env python3
"""
Simple HTTP server for Kajal Aggarwal Gallery
Serves index.html at /, sync.html at /sync, and exposes:

    GET /mask?url=<image url>

which runs MediaPipe's person segmenter on the photo and answers with JSON:

    { ok, source: "mediapipe", person: <alpha-mask data URL>,
      bands: [band0, band1, band2] }   # feathered depth-band masks

The click-preview's spatial 2.5D scene consumes `person` for the pop/echo
layers and `bands` for the depth-parallax slices; the browser-side heuristic
pipeline remains as a fallback when this service is unavailable.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from collections import deque
from functools import partial
from threading import Lock
from urllib.parse import parse_qs, urlparse
import base64
import json
import os
import urllib.request

import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

PORT = 8384
ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.environ.get('MASK_MODEL', '/tmp/mask_model/selfie_segmenter.tflite')
MODEL_URL = ('https://storage.googleapis.com/mediapipe-models/image_segmenter/'
             'selfie_segmenter/float16/latest/selfie_segmenter.tflite')
PREVIEW_W, PREVIEW_H = 64, 85   # band grid, same as the browser pipeline
SEG_W = 256                     # downscale before segmentation (speed)

_lock = Lock()
_segmenter = None
_cache = {}


def ensure_model():
    if os.path.exists(MODEL_PATH):
        return
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)


def get_segmenter():
    global _segmenter
    if _segmenter is None:
        ensure_model()
        options = vision.ImageSegmenterOptions(
            base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
            output_confidence_masks=True,
        )
        _segmenter = vision.ImageSegmenter.create_from_options(options)
    return _segmenter


def fetch_image(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    return cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)


def segment_person(url):
    """Return the person confidence mask (H x W float) at SEG_W width."""
    img = fetch_image(url)
    if img is None:
        return None
    h, w = img.shape[:2]
    small = cv2.resize(img, (SEG_W, max(1, int(h * SEG_W / w))),
                       interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    result = get_segmenter().segment(
        mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    if result.confidence_masks:
        mask = result.confidence_masks[0]
        # mediapipe 1.x returns task Images, not arrays
        if hasattr(mask, 'numpy_view'):
            conf = np.asarray(mask.numpy_view())
        elif hasattr(mask, 'to_numpy'):
            conf = mask.to_numpy()
        else:
            conf = np.asarray(mask)
        return np.squeeze(conf).astype(np.float32)
    if result.category_mask is not None:
        return np.asarray(result.category_mask).astype(np.float32)
    return None


def png_data_url(alpha):
    rgba = np.dstack([np.full(alpha.shape, 255, np.uint8)] * 3 + [alpha])
    ok, buf = cv2.imencode('.png', rgba)
    return 'data:image/png;base64,' + base64.b64encode(buf.tobytes()).decode()


def person_mask_url(conf):
    """Feathered alpha mask of the person, for the pop/echo layers."""
    alpha = (np.clip(conf, 0, 1) * 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 3)
    return png_data_url(alpha)


def bands_from_person(person):
    """BFS depth from the person + feathered band weights -> band data URLs."""
    h, w = person.shape
    depth = np.full((h, w), -1, dtype=np.int32)
    queue = deque()
    for y, x in zip(*np.nonzero(person)):
        depth[y, x] = 0
        queue.append((int(y), int(x)))
    while queue:
        y, x = queue.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and depth[ny, nx] < 0:
                depth[ny, nx] = depth[y, x] + 1
                queue.append((ny, nx))
    d = depth.astype(np.float32)
    weights = [
        np.clip(1 - d / 1.6, 0, 1),
        np.clip(1 - np.abs(d - 1) / 1.6, 0, 1),
        np.clip(1 - np.abs(d - 2) / 2.5, 0, 1),
    ]
    for weight in weights:
        weight[depth < 0] = 0
    total = weights[0] + weights[1] + weights[2]
    urls = []
    for band in range(3):
        alpha = np.where(total > 0, 255 * weights[band] / np.maximum(total, 1e-6), 0)
        urls.append(png_data_url(alpha.astype(np.uint8)))
    return urls


def compute(url):
    conf = segment_person(url)
    if conf is None:
        return {'ok': False, 'error': 'segmentation failed'}
    person_grid = cv2.resize((conf > 0.5).astype(np.float32),
                             (PREVIEW_W, PREVIEW_H), interpolation=cv2.INTER_AREA)
    person = (person_grid > 0.5).astype(np.int32)
    if person.mean() < 0.01:
        return {'ok': False, 'error': 'no person detected'}
    return {
        'ok': True,
        'source': 'mediapipe',
        'person': person_mask_url(conf),
        'bands': bands_from_person(person),
        'coverage': round(float(person.mean()), 3),
    }


class CustomHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        # Route /mask to the MediaPipe person-mask service
        if self.path.startswith('/mask'):
            url = (parse_qs(urlparse(self.path).query).get('url') or [''])[0]
            if not url:
                return self._reply(400, {'ok': False, 'error': 'missing url'})
            with _lock:
                if url not in _cache:
                    try:
                        _cache[url] = compute(url)
                    except Exception as exc:  # keep the service alive
                        _cache[url] = {'ok': False, 'error': str(exc)}
                payload = _cache[url]
            return self._reply(200, payload)

        # Route /sync to sync.html
        if self.path == '/sync' or self.path == '/sync/':
            self.path = '/sync.html'

        # Route / to index.html
        if self.path == '/' or self.path == '':
            self.path = '/index.html'

        return SimpleHTTPRequestHandler.do_GET(self)

    def _reply(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # Custom logging
        print(f"[{self.log_date_time_string()}] {format % args}")


def run(server_class=ThreadingHTTPServer, handler_class=CustomHandler, port=PORT):
    os.chdir(ROOT)

    server_address = ('', port)
    httpd = server_class(server_address, handler_class)

    print(f"Starting server on port {port}...")
    print(f"  Main site: http://localhost:{port}/")
    print(f"  Sync dashboard: http://localhost:{port}/sync")
    print(f"  Person masks: http://localhost:{port}/mask?url=...")
    print("Press Ctrl+C to stop")

    httpd.serve_forever()


if __name__ == '__main__':
    run()