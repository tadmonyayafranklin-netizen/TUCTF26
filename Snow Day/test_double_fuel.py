import socket, time, select, re, json
from render import TrueColorScreen
from test_transfer import FONT_3X5, read_for, get_pixel, decode_sign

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

r0 = ''.join(scr.chars[0]).rstrip()
print("INIT R0:", r0)
code = decode_sign(scr)
print("CODE:", code)

def radio(cmd):
    s.sendall(b'/')
    scr.feed(read_for(s, 0.3))
    s.sendall(cmd.encode() + b'\r')
    scr.feed(read_for(s, 1.2))
    r0 = ''.join(scr.chars[0]).rstrip()
    r22 = ''.join(scr.chars[22]).rstrip()
    print(f"[{cmd}] -> R0: {r0} | R22: {r22}", flush=True)
    return r0, r22

_, who_resp = radio("who")
you = re.search(r'(\d+) \(you, (\d+) gal\)', who_resp)
you_id = you.group(1)
fuel = int(you.group(2))

for _ in range(3):
    r0, _ = radio(f"transfer {you_id} {fuel} {code}")
    m = re.search(r'Fuel \[.*?\]\s+(\d+)', r0)
    if m:
        fuel = int(m.group(1))
    radio("who")

# Also capture map
s.sendall(b'm')
scr.feed(read_for(s, 0.5))
scr.to_pixel_png('map_test.png', scale=8)
# Save map RGB grid
grid = [[get_pixel(scr, px, py) for px in range(80)] for py in range(48)]
json.dump(grid, open('map_grid.json', 'w'))

s.sendall(b'q')
s.close()
