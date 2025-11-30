import os
import shutil
from apscheduler.schedulers.background import BackgroundScheduler

from .cloak_engine import protect_image
from .utils import MEDIA_IN

PENDING = os.path.join(MEDIA_IN, "pending")
os.makedirs(PENDING, exist_ok=True)

# =============== GLOBAL SCHEDULER =============== #
scheduler = None


def process_pending():
    """
    Worker yang memproses file dalam media_in/pending.
    """
    files = [f for f in os.listdir(PENDING) if f.lower().endswith((".jpg",".png",".jpeg"))]

    for fn in files:
        path = os.path.join(PENDING, fn)
        try:
            out, s1, s2 = protect_image(path)

            processed_folder = os.path.join(MEDIA_IN, "processed")
            os.makedirs(processed_folder, exist_ok=True)

            shutil.move(path, os.path.join(processed_folder, fn))
            print(f"[WORKER] Processed {fn} → {out}")

        except Exception as e:
            print(f"[WORKER] Error processing {fn}: {e}")


def start_scheduler():
    """
    Start APScheduler once.
    """
    global scheduler

    if scheduler is None:
        scheduler = BackgroundScheduler()
        scheduler.add_job(process_pending, "interval", seconds=20)
        scheduler.start()
        print("Scheduler started.")
    else:
        print("Scheduler already running.")
