"""Downloads Depth Anything V2 Small (ONNX, Apache-2.0, ~100 MB) to models/depth_anything_v2_small.onnx.
Usage: python tools/fetch_depth_model.py"""
import os, urllib.request
URL = 'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx'
OUT = os.environ.get('DEPTH_MODEL', 'models/depth_anything_v2_small.onnx')
os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
if os.path.exists(OUT) and os.path.getsize(OUT) > 10_000_000:
    print('already there:', OUT)
else:
    print('downloading', URL); urllib.request.urlretrieve(URL, OUT); print('ok', OUT, os.path.getsize(OUT)//1_000_000, 'MB')
