import os
import time
import subprocess
import logging
import hashlib
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
INPUT_DIR = os.path.join(ROOT, 'inputs', '表格备货单')  # 可按需修改
STATE_FILE = os.path.join(ROOT, 'outputs', 'file_watcher_state.txt')
LOG_FILE = os.path.join(ROOT, 'outputs', 'auto_run.log')
MAIN_SCRIPT = os.path.join(ROOT, 'main_large_data.py')
POLL_INTERVAL = 10  # 秒
STABLE_WAIT = 8  # 文件稳定（大小不变）等待秒数

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(filename=LOG_FILE, level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

def file_hash(path):
    h = hashlib.sha1()
    try:
        with open(path, 'rb') as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None

def load_seen():
    if not os.path.exists(STATE_FILE):
        return set()
    try:
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return set(line.strip() for line in f if line.strip())
    except Exception:
        return set()

def save_seen(seen):
    try:
        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            for s in sorted(seen):
                f.write(s + '\n')
    except Exception:
        pass

def find_excel_files():
    exts = ('.xls', '.xlsx', '.xlsm')
    if not os.path.isdir(INPUT_DIR):
        return []
    files = []
    for root, _, filenames in os.walk(INPUT_DIR):
        for fn in filenames:
            if fn.lower().endswith(exts):
                files.append(os.path.join(root, fn))
    return sorted(files)

def wait_until_stable(path, timeout=STABLE_WAIT):
    try:
        prev_size = os.path.getsize(path)
    except Exception:
        return False
    waited = 0
    while waited < timeout:
        time.sleep(1)
        waited += 1
        try:
            size = os.path.getsize(path)
        except Exception:
            return False
        if size == prev_size:
            return True
        prev_size = size
    return False

def run_main_with_file(input_path=None):
    cmd = [sys.executable, MAIN_SCRIPT]
    env = os.environ.copy()
    if input_path:
        env['LDP_INPUT_FILE'] = input_path
    logging.info(f"开始运行主程序，input={input_path}")
    try:
        proc = subprocess.run(cmd, env=env, cwd=ROOT, capture_output=True, text=True, timeout=60*60)
        logging.info(f"主程序退出码: {proc.returncode}")
        if proc.stdout:
            logging.info(proc.stdout)
        if proc.stderr:
            logging.error(proc.stderr)
    except subprocess.TimeoutExpired:
        logging.error("主程序超时")
    except Exception as e:
        logging.exception("调用主程序失败: %s", e)

def main():
    logging.info("file_watcher 启动")
    seen = load_seen()
    try:
        while True:
            files = find_excel_files()
            for path in files:
                key = path + '|' + (file_hash(path) or '')
                if key in seen:
                    continue
                # 等待文件稳定
                if not wait_until_stable(path):
                    logging.info(f"文件未稳定，跳过: {path}")
                    continue
                # 运行主程序（传入文件路径作为环境变量）
                run_main_with_file(path)
                seen.add(key)
                save_seen(seen)
            time.sleep(POLL_INTERVAL)
    except KeyboardInterrupt:
        logging.info("file_watcher 停止（KeyboardInterrupt）")
    except Exception:
        logging.exception("file_watcher 异常退出")

if __name__ == '__main__':
    main()
