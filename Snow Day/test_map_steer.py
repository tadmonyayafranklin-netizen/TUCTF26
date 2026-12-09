import socket, time, select, re
from render import TrueColorScreen
from test_transfer import read_for, get_pixel, decode_sign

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
for _ in range(4):
    scr.feed(read_for(s, 0.3))

def find_orange(scr):
    pts = []
    for py in range(2, 40):
        for px in range(8, 72):
            r, g, b = get_pixel(scr, px, py)
            if r > 200 and 50 < g < 235 and b < 150:
                pts.append((px, py, (r,g,b)))
    return pts

# Open map
s.sendall(b'm')
scr.feed(read_for(s, 0.5))
print("INIT ORANGE ON MAP:", find_orange(scr))

# Try steering right ('d') while map is open!
s.sendall(b'd')
for i in range(8):
    scr.feed(read_for(s, 0.25))
    r0 = ''.join(scr.chars[0]).rstrip()
    print(f"t={(i+1)*0.25:.2f}s R0={r0} orange={find_orange(scr)}")

s.sendall(b' ')
scr.feed(read_for(s, 0.3))
print("AFTER SPACE:", find_orange(scr))
s.sendall(b'q')
s.close()
