import numpy as np

def generate_prnu(h, w, seed=None):
    if seed is not None:
        np.random.seed(seed)
    # small multiplicative pattern with subtle spatial correlation
    base = np.random.normal(loc=0.0, scale=1.0, size=(h,w))
    # smooth with gaussian filter (approx)
    from scipy.ndimage import gaussian_filter
    prnu = gaussian_filter(base, sigma=3.0)
    prnu = (prnu - prnu.mean()) / (prnu.std() + 1e-9)
    return prnu

def inject_prnu(img_np, strength=0.001, seed=None):
    h,w,c = img_np.shape
    prnu = generate_prnu(h,w,seed=seed)[:,:,None]
    out = img_np.astype(float) * (1.0 + prnu * strength)
    return np.clip(out, 0, 255).astype('uint8')
