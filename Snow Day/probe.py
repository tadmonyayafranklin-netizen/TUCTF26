import socket, time, sys

class Screen:
    def __init__(self, w=80, h=24):
        self.w = w
        self.h = h
        self.grid = [[' ']*w for _ in range(h)]
        self.r = 0
        self.c = 0
    def feed(self, data):
        s = data.decode('utf-8', errors='replace')
        i = 0
        while i < len(s):
            ch = s[i]
            if ch == '\x1b':
                if i+1 < len(s) and s[i+1] == '[':
                    j = i+2
                    while j < len(s) and s[j] in '0123456789;?':
                        j += 1
                    if j < len(s):
                        params = s[i+2:j]
                        cmd = s[j]
                        self.csi(params, cmd)
                        i = j + 1
                        continue
                i += 1
            elif ch == '\r':
                self.c = 0
                i += 1
            elif ch == '\n':
                self.r = min(self.h-1, self.r+1)
                i += 1
            elif ch >= ' ':
                if 0 <= self.r < self.h and 0 <= self.c < self.w:
                    self.grid[self.r][self.c] = ch
                self.c += 1
                if self.c >= self.w:
                    self.c = self.w - 1
                i += 1
            else:
                i += 1
    def csi(self, params, cmd):
        if cmd == 'H' or cmd == 'f':
            parts = params.split(';') if params else ['1','1']
            r = int(parts[0]) if parts[0] else 1
            c = int(parts[1]) if len(parts)>1 and parts[1] else 1
            self.r = max(0, min(self.h-1, r-1))
            self.c = max(0, min(self.w-1, c-1))
        elif cmd == 'J':
            if params == '2' or params == '':
                self.grid = [[' ']*self.w for _ in range(self.h)]
        elif cmd == 'K':
            for col in range(self.c, self.w):
                self.grid[self.r][col] = ' '
    def dump(self):
        return '\n'.join(''.join(row) for row in self.grid)

def read_until_quiet(s, first_timeout=10.0, quiet_timeout=0.5):
    s.settimeout(first_timeout)
    buf = b''
    try:
        chunk = s.recv(65536)
        if chunk:
            buf += chunk
    except socket.timeout:
        return buf
    s.settimeout(quiet_timeout)
    while True:
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
        except socket.timeout:
            break
    return buf

t0 = time.time()
s = None
for attempt in range(3):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        s.connect(('159.89.218.245', 30009))
        break
    except Exception as e:
        print(f"attempt {attempt} failed: {e}", flush=True)
        s.close()
        time.sleep(5)
if s is None:
    raise SystemExit("failed to connect")
print(f"[{time.time()-t0:.2f}s] connected", flush=True)
scr = Screen()
d0 = read_until_quiet(s, 10.0, 0.5)
print(f"[{time.time()-t0:.2f}s] d0 len={len(d0)}", flush=True)
scr.feed(d0)

s.sendall(b'1')
d1 = read_until_quiet(s, 5.0, 0.5)
print(f"[{time.time()-t0:.2f}s] d1 len={len(d1)}", flush=True)
open('raw_d1.bin', 'wb').write(d1)
scr.feed(d1)
print("=== AFTER 1 ===")
print(scr.dump())

s.sendall(b'm')
d2 = read_until_quiet(s, 5.0, 0.5)
print(f"[{time.time()-t0:.2f}s] d2 len={len(d2)}", flush=True)
open('raw_d2.bin', 'wb').write(d2)
scr.feed(d2)
print("=== AFTER M ===")
print(scr.dump())

s.sendall(b'm')
_ = read_until_quiet(s, 2.0, 0.3)

s.sendall(b'/')
d3 = read_until_quiet(s, 5.0, 0.5)
print(f"[{time.time()-t0:.2f}s] d3 len={len(d3)}", flush=True)
open('raw_d3.bin', 'wb').write(d3)
scr.feed(d3)
print("=== AFTER / ===")
print(scr.dump())
s.close()
