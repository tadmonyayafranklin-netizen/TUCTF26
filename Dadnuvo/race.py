import os, pty, select, time, sys, pyte

BIN="./car-game-connect"
screen = pyte.Screen(140, 50)
stream = pyte.ByteStream(screen)

pid, fd = pty.fork()
if pid == 0:
    os.environ["TERM"]="xterm-256color"
    os.execv(BIN, [BIN, "chal.tuctf.com:7401", "-n", "lagtest77", "-r", "solo-lag", "--bus", "udp"])

def pump(dur):
    end=time.time()+dur
    while time.time()<end:
        r,_,_=select.select([fd],[],[],0.05)
        if r:
            try: data=os.read(fd,65536)
            except OSError: return
            if not data: return
            stream.feed(data)

def show(tag):
    print(f"===== {tag} =====")
    for l in screen.display: print(l.rstrip())

pump(3); show("after-connect")
os.write(fd,b"\r")
pump(4); show("lobby-ready")
# wait for race to start
pump(8); show("race")
# hold throttle
t0=time.time()
while time.time()-t0 < 20:
    os.write(fd,b"w")
    pump(0.2)
    os.write(fd,b"\x00")  # nothing
show("after-driving-20s")
pump(60); show("later")
os.kill(pid,9)