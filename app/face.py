from PIL import Image
import numpy as np
import cv2

def resize_for_mtcnn(img, max_side=600):
    w, h = img.size
    m = max(w, h)
    if m > max_side:
        scale = max_side / m
        img = img.resize((int(w*scale), int(h*scale)))
    return img

def embedding_fallback(image_path):
    img = Image.open(image_path).convert("L").resize((64,64))
    arr = np.array(img).astype("float32") / 255.0
    emb = []
    for r in range(0,64,8):
        for c in range(0,64,8):
            block = arr[r:r+8, c:c+8]
            emb.append(block.mean())
            emb.append(block.std())
    emb = np.array(emb, dtype="float32")
    n = np.linalg.norm(emb)
    if n > 0:
        emb = emb / n
    return emb.tolist()

def try_get_embedding(image_path):
    # Open image + resize (fix slow MTCNN)
    img = Image.open(image_path).convert("RGB")
    img_resized = resize_for_mtcnn(img)

    # ----- TRY FACENET -----
    try:
        import torch
        from facenet_pytorch import InceptionResnetV1, MTCNN
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        mtcnn = MTCNN(select_largest=True, device=device)

        face = mtcnn(img_resized)
        if face is None:
            raise Exception("MTCNN no face")

        if face.dim() == 3:
            face = face.unsqueeze(0).to(device)

        resnet = InceptionResnetV1(pretrained="vggface2").eval().to(device)
        with torch.no_grad():
            emb = resnet(face).cpu().numpy()[0]

        emb = emb.astype("float32")
        n = np.linalg.norm(emb)
        if n > 0:
            emb = emb / n

        print(">>> FACENET embedding OK")
        return emb.tolist()

    except Exception as e:
        print(">>> FACENET FAILED:", e)

    # ----- FALLBACK: HAAR CASCADE -----
    try:
        cv_img = cv2.imread(image_path)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        if len(faces) > 0:
            (x,y,w,h) = faces[0]
            crop = gray[y:y+h, x:x+w]
            crop = cv2.resize(crop, (64, 64))
            arr = crop.astype("float32") / 255.0
            emb = arr.flatten()
            emb = emb / (np.linalg.norm(emb) + 1e-9)
            print(">>> HAAR embedding OK")
            return emb.tolist()
    except:
        pass

    # ----- LAST FALLBACK -----
    print(">>> FALLBACK embedding")
    return embedding_fallback(image_path)
