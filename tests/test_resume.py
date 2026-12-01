"""Kill -9 the crawler mid-run, restart it, and prove the data equals an uninterrupted run (no gaps, no duplicates).
Usage: python tests/test_resume.py   (starts its own mock on port 8791)"""
import hashlib, os, signal, sqlite3, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT, N = "8791", "70"
BASE = "http://127.0.0.1:" + PORT


def digest(path):
    c = sqlite3.connect(path)
    rows = c.execute("SELECT store_id,keyword,day,position,product_id,price,in_stock,sponsored FROM results ORDER BY 1,2,3,4").fetchall()
    done = c.execute("SELECT count(*) FROM searches WHERE status='complete'").fetchone()[0]
    dup = c.execute("SELECT count(*) FROM (SELECT 1 FROM results GROUP BY store_id,keyword,day,position HAVING count(*)>1)").fetchone()[0]
    return hashlib.sha256(repr(rows).encode()).hexdigest()[:16], len(rows), done, dup


def crawl(db, kill_after=None):
    p = subprocess.Popen([sys.executable, "-m", "peakfuel.crawl", "--base", BASE, "--db", db, "--workers", "8", "--day", "2026-11-03", "--store", "S01,S04,S08"], cwd=ROOT,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if kill_after:
        time.sleep(kill_after); p.send_signal(signal.SIGKILL); p.wait()
        print("  SIGKILLed after %ss" % kill_after)
    else:
        out = p.communicate()[0]; print("  " + out.strip().splitlines()[-1])


if __name__ == "__main__":
    mock = subprocess.Popen([sys.executable, "quickshelf_mock.py", "--port", PORT], cwd=ROOT, stdout=subprocess.DEVNULL)
    time.sleep(1)
    for f in ("/tmp/resume_a.db", "/tmp/resume_b.db"):
        for s in ("", "-wal", "-shm"):
            if os.path.exists(f + s): os.remove(f + s)
    try:
        print("A: uninterrupted"); crawl("/tmp/resume_a.db")
        print("B: killed three times (2s, 3s, 5s), then restarted"); crawl("/tmp/resume_b.db", kill_after=2); crawl("/tmp/resume_b.db", kill_after=3); crawl("/tmp/resume_b.db", kill_after=5)
        print("  after kill: (hash, rows, complete searches, duplicate rows) = %s" % (digest("/tmp/resume_b.db"),))
        print("  restart:"); crawl("/tmp/resume_b.db")
        a, b = digest("/tmp/resume_a.db"), digest("/tmp/resume_b.db")
        print("A", a); print("B", b)
        assert a == b and b[3] == 0, "MISMATCH"
        print("C: Ctrl+C (SIGINT) stops promptly and keeps progress")
        for f in ("/tmp/resume_c.db",):
            if os.path.exists(f): os.remove(f)
        p = subprocess.Popen([sys.executable, "-m", "peakfuel.crawl", "--base", BASE, "--db", "/tmp/resume_c.db", "--workers", "8", "--day", "2026-11-03"],
                             cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        time.sleep(4); t0 = time.time(); p.send_signal(signal.SIGINT); out = p.communicate(timeout=30)[0]
        took = time.time() - t0
        print("  exited %.1fs after Ctrl+C; saved complete searches: %d" % (took, digest("/tmp/resume_c.db")[2]))
        assert took < 15, "Ctrl+C took too long"
        print("PASS: resumed run equals uninterrupted run, no duplicates")
    finally:
        mock.kill()
