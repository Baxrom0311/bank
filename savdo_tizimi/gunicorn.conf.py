import multiprocessing
import os
import tempfile


bind = f"0.0.0.0:{os.getenv('PORT', '10000')}"
workers = int(os.getenv('WEB_CONCURRENCY', max(2, multiprocessing.cpu_count() // 2 or 1)))
threads = int(os.getenv('GUNICORN_THREADS', '1'))
timeout = int(os.getenv('GUNICORN_TIMEOUT', '120'))
accesslog = '-'
errorlog = '-'
worker_tmp_dir = '/dev/shm' if os.path.isdir('/dev/shm') else tempfile.gettempdir()
