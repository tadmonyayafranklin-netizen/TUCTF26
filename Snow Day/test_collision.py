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

code = decode_sign(scr)
def radio(cmd):
    s.sendall(b'/')
    scr.feed(read_for(s, 0.25))
    s.sendall(cmd.encode() + b'\r')
    scr.feed(read_for(s, 1.0))

_, _ = radio("who"), None
r22 = ''.join(scr.chars[22]).rstrip()
m = re.search(r'(\d+) \(you, (\d+) gal\)', r22)
you_id, fuel = m.group(1), int(m.group(2))
radio(f"transfer {you_id} {fuel} {code}")
radio(f"transfer {you_id} {min(200, fuel*2)} {code}")

s.sendall(b'm')
scr.feed(read_for(s, 0.8))

def pos():
    for py in range(2, 36):
        for px in range(8, 72):
            r, g, b = get_pixel(scr, px, py)
            if r > 220 and 100 < g < 235 and b < 150:
                return (px, py)
    return None

print("START:", pos())
# Try pressing w (into building above (14,6))
s.sendall(b'w')
for i in range(4):
    scr.feed(read_for(s, 0.25))
    print(f"after w {i}:", pos(), ''.join(scr.chars[0]).rstrip(), ''.join(scr.chars[22]).rstrip())

# Now try single-step right: send 'd', sleep 0.05, send ' '
for k in range(5):
    s.sendall(b'd')
    scr.feed(read_for(s, 0.15))
    s.sendall(b' ')
    scr.feed(read_for(s, 0.2))
    print(f"step {k}:", pos(), ''.join(scr.chars[0]).rstrip())

s.sendall(b'q')
s.close()
