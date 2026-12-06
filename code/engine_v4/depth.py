"""Depth map (disparity, 1=near 0=far) for a painted frame with Depth Anything V2 (ONNX, CPU).
Usage: python3 depth.py IN.png OUT_depth.png"""
import sys, numpy as np, cv2, onnxruntime as ort
import os
MODEL = os.environ.get('DEPTH_MODEL', 'models/depth_anything_v2_small.onnx')  # onnx-community/depth-anything-v2-small, onnx/model.onnx
def depth(path):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    h, w = im.shape[:2]; H = 518; Wd = int(round(H*w/h/14))*14
    x = cv2.resize(im, (Wd, H), interpolation=cv2.INTER_CUBIC)
    x = (x-np.array([0.485,0.456,0.406]))/np.array([0.229,0.224,0.225])
    x = x.transpose(2,0,1)[None].astype(np.float32)
    s = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 1), np.percentile(d, 99.5)
    return np.clip((d-lo)/(hi-lo), 0, 1)
if __name__ == '__main__':
    d = depth(sys.argv[1]); cv2.imwrite(sys.argv[2], (d*65535).astype(np.uint16))
