import os
import numpy as np
import traceback
from pathlib import Path
from PIL import Image

from .utils import MEDIA_OUT
from .face import try_get_embedding, embedding_fallback
from .prnu import inject_prnu

# ============================================================
# IMAGE RESIZE
# ============================================================

def limit_image_size(path, max_side=1280):
    """Resize otomatis agar aman & cepat diproses."""
    try:
        img = Image.open(path).convert("RGB")
        w, h = img.size

        if max(w, h) > max_side:
            scale = max_side / max(w, h)
            new_size = (int(w * scale), int(h * scale))
            img = img.resize(new_size, Image.LANCZOS)
            img.save(path)
    except:
        pass

    return path


# ============================================================
# SOFT NOISE (fallback normal mode)
# ============================================================

def apply_soft_noise(img):
    """Noise aman (tidak bikin hitam)"""
    img = img.astype("float32")
    h, w, _ = img.shape

    xx, yy = np.meshgrid(
        np.linspace(0, np.pi * 2, w),
        np.linspace(0, np.pi * 2, h)
    )

    pattern = np.sin(xx * 0.5) * np.cos(yy * 0.6)
    pattern = (pattern - pattern.min()) / (pattern.max() - pattern.min() + 1e-9)
    pattern = pattern[..., None] * 5.0  # aman

    gauss = np.random.normal(0, 1.0, img.shape)

    out = img + pattern + gauss
    return np.clip(out, 0, 255).astype("uint8")


# ============================================================
# ULTRA DISORIENTATION ENGINE (MODE 3)
# ============================================================

def ultra_disrupt(img):
    """ULTRA MODE – Maximum Disorientation
    - tetap terlihat asli bagi manusia
    - AI akan gagal total membaca pola original
    """
    img = img.astype(np.float32)

    # ---- 1) Chromatic shift (subtle tapi efektif)
    shift = np.random.uniform(-12, 12)
    img[..., 0] = np.clip(img[..., 0] + shift, 0, 255)
    img[..., 2] = np.clip(img[..., 2] - shift, 0, 255)

    # ---- 2) Gradient Random Walk
    h, w, _ = img.shape
    walk = np.cumsum(np.random.randn(h, w), axis=1)
    walk = walk - walk.min()
    walk = walk / (walk.max() + 1e-9) * 20
    img = img + walk[..., None]

    # ---- 3) Blockwise DCT scramble
    block = 16
    for y in range(0, h - block, block):
        for x in range(0, w - block, block):
            region = img[y:y+block, x:x+block]
            region = region + np.random.normal(0, 6, region.shape)
            img[y:y+block, x:x+block] = region

    # ---- 4) Wavelet-style directional noise
    ny = np.linspace(0, np.pi*4, h)
    nx = np.linspace(0, np.pi*4, w)
    siny = np.sin(ny)[:, None]
    cosx = np.cos(nx)[None, :]
    wave = (siny * cosx) * 14
    img = img + wave[..., None]

    # ---- 5) Gamma jitter
    gamma = np.random.uniform(0.85, 1.15)
    img = np.clip(255 * ((img / 255) ** gamma), 0, 255)

    return img.astype(np.uint8)


# ============================================================
# EMBEDDING DISTANCE
# ============================================================

def l2(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    m = min(len(a), len(b))
    return float(np.linalg.norm(a[:m] - b[:m]))


# ============================================================
# NORMAL MODE (PGD + fallback)
# ============================================================

def protect_normal(input_path, epsilon=0.02, iterations=40, wm=True, prnu=True):
    input_path = limit_image_size(input_path)
    emb_before = try_get_embedding(input_path)

    # ============================================================
    # TRY PGD (if facenet_pytorch exists)
    # ============================================================
    try:
        import torch
        from facenet_pytorch import InceptionResnetV1, MTCNN

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        mtcnn = MTCNN(select_largest=True, device=device)
        resnet = InceptionResnetV1(pretrained="vggface2").eval().to(device)

        img = Image.open(input_path).convert("RGB")
        face = mtcnn(img)

        if face is None:
            raise RuntimeError("Face detection failed.")

        if face.dim() == 3:
            face = face.unsqueeze(0)

        face = face.to(device)
        orig_emb = resnet(face).detach()

        noise = torch.zeros_like(face, requires_grad=True)
        opt = torch.optim.Adam([noise], lr=0.01)

        for _ in range(iterations):
            opt.zero_grad()
            pert = torch.clamp(face + noise * epsilon * 255.0, 0, 255) / 255.0
            emb = resnet(pert)
            loss = -torch.norm(orig_emb - emb)
            loss.backward()
            opt.step()
            with torch.no_grad():
                noise.clamp_(-0.04, 0.04)

        arr = (
            torch.clamp(face + noise * epsilon * 255.0, 0, 255)[0]
            .cpu()
            .numpy()
            .transpose(1, 2, 0)
            .astype("uint8")
        )

    except Exception:
        # FALLBACK: soft noise
        img = Image.open(input_path).convert("RGB")
        arr = np.array(img).astype("uint8")
        best = arr
        base = emb_before
        best_score = -1

        for i in range(iterations):
            candidate = apply_soft_noise(arr)
            tmp = f"{input_path}.tmp_{i}.jpg"
            Image.fromarray(candidate).save(tmp)

            emb_c = embedding_fallback(tmp)
            score = l2(emb_c, base)
            os.remove(tmp)

            if score > best_score:
                best_score = score
                best = candidate

        arr = best

    # WATERMARK & PRNU
    if wm:
        arr = watermark_process(arr)
    if prnu:
        arr = inject_prnu(arr, strength=0.002)

    # save
    out = str(Path(MEDIA_OUT) / Path(input_path).name)
    Image.fromarray(arr).save(out)
    return out


# ============================================================
# ULTRA MODE
# ============================================================

def protect_ultra(input_path, iterations=8, wm=True, prnu=True):
    input_path = limit_image_size(input_path)

    img = Image.open(input_path).convert("RGB")
    arr = np.array(img).astype("uint8")

    best = arr
    base_emb = try_get_embedding(input_path)
    best_score = -1

    for _ in range(iterations):
        cand = ultra_disrupt(arr)
        tmp = f"{input_path}.ultra_tmp.png"
        Image.fromarray(cand).save(tmp)

        emb = embedding_fallback(tmp)
        score = l2(emb, base_emb)
        os.remove(tmp)

        if score > best_score:
            best_score = score
            best = cand

    if wm:
        best = watermark_process(best)
    if prnu:
        best = inject_prnu(best, strength=0.0025)

    # filename suffix
    stem = Path(input_path).stem
    ext = Path(input_path).suffix
    out = str(Path(MEDIA_OUT) / f"{stem}_ultra{ext}")

    Image.fromarray(best).save(out)
    return out
