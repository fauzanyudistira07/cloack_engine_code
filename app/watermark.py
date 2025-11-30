import numpy as np

def watermark_process(img_np):
    """
    Watermark tanpa pywt (Python 3.12 compatible).
    Menggunakan micro noise berbasis hash sehingga:
    - Tidak terlihat manusia
    - Stabil per-image
    - Konsisten (bukan random)
    """

    h, w, c = img_np.shape
    img = img_np.astype("float32")

    # Hash deterministik dari isi gambar
    seed = int(np.sum(img_np)) % 2_000_000_000
    rng = np.random.default_rng(seed)

    # Buat noise halus
    noise = rng.normal(0, 0.6, size=img.shape)  # ±0.6 pixel, invisible

    # Tambahkan micro noise
    out = img + noise

    return np.clip(out, 0, 255).astype("uint8")
