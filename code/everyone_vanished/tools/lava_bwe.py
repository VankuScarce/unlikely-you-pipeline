"""Bandwidth-extend a 24 kHz TTS voice to 48 kHz with LavaSR v2 (Apache-2.0).
Keeps the ORIGINAL audio below CUTOFF Hz and only takes the model's prediction above it.
Usage: lava_bwe.py IN.wav OUT.wav [cutoff_hz=11000]"""
import sys, types, torch, torchaudio, numpy as np, soundfile as sf, librosa
from huggingface_hub import snapshot_download
from vocos import Vocos
from vocos.modules import safe_log
import yaml

class Mel(torch.nn.Module):
    def __init__(s, sample_rate=44100, n_fft=2048, hop_length=512, n_mels=80, padding="same", f_min=0, f_max=8000, norm="slaney", mel_scale="slaney"):
        super().__init__(); s.padding = padding
        s.mel_spec = torchaudio.transforms.MelSpectrogram(sample_rate=sample_rate, n_fft=n_fft, hop_length=hop_length, n_mels=n_mels,
            center=padding == "center", power=1, f_min=f_min, f_max=f_max, norm=norm, mel_scale=mel_scale)
    def forward(s, audio, **kw):
        if s.padding == "same":
            pad = s.mel_spec.win_length - s.mel_spec.hop_length
            audio = torch.nn.functional.pad(audio, (pad // 2, pad // 2), mode="reflect")
        return safe_log(s.mel_spec(audio))

def head_forward(self, x):
    x = self.out(x).transpose(1, 2); mag, p = x.chunk(2, dim=1)
    mag = torch.clip(torch.exp(mag), max=1e3)
    return self.istft(mag * (torch.cos(p) + 1j * torch.sin(p)))

def load():
    d = snapshot_download("YatharthS/LavaSR", allow_patterns=["enhancer_v2/*"]) + "/enhancer_v2"
    cfg = yaml.safe_load(open(d + "/config.yaml"))
    fe = cfg.pop("feature_extractor")["init_args"]
    import vocos.models, vocos.heads
    bb = vocos.models.VocosBackbone(**cfg["backbone"]["init_args"])
    hd = vocos.heads.ISTFTHead(**cfg["head"]["init_args"])
    m = Vocos(feature_extractor=Mel(**fe), backbone=bb, head=hd)
    m.load_state_dict(torch.load(d + "/pytorch_model.bin", map_location="cpu")); m.eval()
    m.head.forward = types.MethodType(head_forward, m.head)
    return m

def merge(orig48, pred48, cutoff, sr=48000, width=1500):
    n = min(len(orig48), len(pred48)); A = np.fft.rfft(orig48[:n]); B = np.fft.rfft(pred48[:n])
    f = np.fft.rfftfreq(n, 1 / sr); t = np.clip((f - (cutoff - width / 2)) / width, 0, 1); w = 3 * t**2 - 2 * t**3
    low = np.fft.irfft(A * (1 - w), n); high = np.fft.irfft(B * w, n)
    # gate the generated top band with the speech envelope, so pauses stay clean (no hiss)
    hop = 240; m = len(orig48[:n]) // hop
    env = np.sqrt((orig48[:m * hop].reshape(m, hop) ** 2).mean(1) + 1e-12)
    env = np.convolve(env, np.ones(5) / 5, mode="same")
    ref = np.percentile(env, 90); db = 20 * np.log10(env / ref + 1e-9)
    g = np.clip((db + 45) / 15, 0, 1)          # full above -30 dB re loud speech, silent below -45 dB
    g = np.interp(np.arange(n), np.arange(m) * hop + hop / 2, g)
    return low + high * g

if __name__ == "__main__":
    inp, out = sys.argv[1], sys.argv[2]; cutoff = float(sys.argv[3]) if len(sys.argv) > 3 else 11000
    x, sr = sf.read(inp, dtype="float32");  x = x if x.ndim == 1 else x.mean(1)
    orig48 = librosa.resample(x, orig_sr=sr, target_sr=48000, res_type="soxr_vhq")
    x16 = librosa.resample(x, orig_sr=sr, target_sr=16000, res_type="soxr_vhq")
    w48 = torchaudio.functional.resample(torch.tensor(x16)[None], 16000, 48000)
    m = load()
    with torch.no_grad():
        pred = m.head(m.backbone(m.feature_extractor(w48)))[0].numpy()
    y = merge(orig48, pred, cutoff)
    pk = np.abs(y).max(); y = y / pk * 0.97 if pk > 0.97 else y
    sf.write(out, y.astype(np.float32), 48000, subtype="PCM_16")
    print("ok", out, len(y) / 48000, "s")
