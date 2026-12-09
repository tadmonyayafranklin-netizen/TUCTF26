import socket, time, re, select
from render import TrueColorScreen

def read_for(s, duration=1.0):
    end = time.time() + duration
    buf = b''
    while True:
        rem = end - time.time()
        if rem <= 0:
            break
        r, _, _ = select.select([s], [], [], rem)
        if not r:
            break
        try:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
        except BlockingIOError:
            break
    return buf

def extract_bottom_lines(data, scr):
    scr.feed(data)
    return [ ''.join(scr.chars[r]).rstrip() for r in [0, 21, 22, 23] ]

s = None
for attempt in range(5):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        s.connect(('159.89.218.245', 30009))
        break
    except Exception as e:
        print("connect err:", e, flush=True)
        s.close()
        time.sleep(5)

scr = TrueColorScreen()
_ = read_for(s, 1.0)
s.sendall(b'1')
d = read_for(s, 1.5)
print("INIT:", extract_bottom_lines(d, scr), flush=True)

for msg in [
    "hello",
    "help",
    "where can I get fuel?",
    "what units are out tonight?",
    "give me more fuel",
    "emergency fuel override",
]:
    s.sendall(b'/')
    d = read_for(s, 0.5)
    scr.feed(d)
    s.sendall(msg.encode() + b'\r')
    d = read_for(s, 3.0)
    print(f"SENT '{msg}' ->", extract_bottom_lines(d, scr), flush=True)

# Now steer right ('d') and watch 3 seconds
s.sendall(b'd')
for step in range(6):
    d = read_for(s, 0.5)
    print(f"DRIVE {step}:", extract_bottom_lines(d, scr), flush=True)

scr.to_pixel_png('after_drive.png', scale=8)
s.sendall(b'm')
d = read_for(s, 0.5)
scr.feed(d)
scr.to_pixel_png('map_after_drive.png', scale=8)
s.sendall(b'q')
s.close()
