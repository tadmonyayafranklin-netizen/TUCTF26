# TUCTF 2026 — Challenge Collection

A personal collection of artifacts, solve scripts, and writeups from **TUCTF 2026**.
Each directory is one challenge: captured challenge files, the tooling used to
investigate it, and (where recovered) the flag and a short explanation.

> These files are kept for learning and writeup purposes. Flags and challenge
> binaries belong to the TUCTF organizers; the solutions here are my own work.

---

## Contents

| Challenge | Category | Folder | Result |
|-----------|----------|--------|--------|
| Capture the Wrapped | Web / OSINT | [`Capture the Wrapped/`](#capture-the-wrapped) | Decoy flag only |
| Crumb Trail | Automotive / CAN | [`Crumb Trail/`](#crumb-trail) | Tooling / investigation |
| Dadnuvo | Game hacking | [`Dadnuvo/`](#dadnuvo) | Tooling / investigation |
| Dadnuvo 2: Grounded | Game hacking | [`Dadnuvo 2: Grounded/`](#dadnuvo-2-grounded) | Exploit script |
| Dangling | Forensics / Git | [`Dangling/`](#dangling) | ✅ Solved |
| DYNO DAY | Automotive / CAN | [`DYNO DAY/`](#dyno-day) | DBC analysis |
| Faulty archive | Crypto / RSA | [`Faulty archive/`](#faulty-archive) | ✅ Solved |
| Fresh Coat | Web / PHP | [`Fresh Coat/`](#fresh-coat) | Site mirror |
| Magic Star | Forensics / Stego | [`Magic Star/`](#magic-star) | ✅ Solved |
| Ordering | Network forensics | [`Ordering/`](#ordering) | ✅ Solved |
| Print Bait Ooh Ha Ha! | Misc / 3D printing | [`Print Bait Ooh Ha Ha!/`](#print-bait-ooh-ha-ha) | Render artifacts |
| Salt Shed | Pwn | [`Salt Shed/`](#salt-shed) | ✅ Solved |
| Snow Day | Automotive / RE | [`Snow Day/`](#snow-day) | Tooling / investigation |
| Supply Drop | Supply chain / Web | [`Supply Drop/`](#supply-drop) | App + notes |
| Very Loveable | Reverse engineering | [`Very Loveable/`](#very-loveable) | Binary only |
| Vice city circuit | Automotive / CAN | [`Vice city circuit/`](#vice-city-circuit) | Tooling / investigation |

`TUCTF26 — Certificate of Completion.pdf` is the event completion certificate.

---

## Challenge notes

### Capture the Wrapped

A mirrored copy of a Spotify-Wrapped-style web page (`capture-the-wrapped.tuctf.com`).
The page source contains a developer `TODO` comment with a **decoy** flag:

```html
<!-- TODO(dev): remove before launch -> TUCTF{n1c3_try_but_th1s_1s_n0t_1t} -->
```

The real flag is not stored in this repository.

**Files:** `index.html`, `app.js`, `style.css`

---

### Crumb Trail

Automotive challenge. `logged/debug.log` contains an AES test vector
(`AES(TESTTESTTESTTEST)=...`), `logged/flag.enc` is the encrypted flag, and
`logged.zip` is the original bundle. `scan2.py` talks to the challenge's CAN/UDS
service and enumerates diagnostic DIDs across ECUs `7E0`–`7E3`.

**Files:** `scan2.py`, `logged/debug.log`, `logged/flag.enc`, `logged.zip`

---

### Dadnuvo

Racing/game-hacking challenge. `race.py` drives the `car-game-connect` client
through a pseudo-terminal using `pyte`, connects to the live server, and holds the
throttle. Also includes a captured client session (`typescript`), the client
binary, and a local `dadnuvo-client`.

**Files:** `race.py`, `car-game-connect`, `dadnuvo-client`, `typescript`, `race.out`

---

### Dadnuvo 2: Grounded

Sequel to Dadnuvo. `exploit.py` implements the custom UDP join/race protocol
directly (join packet with nonce + username, then race packets), bypassing the
interactive client. `QUICKSTART.md` documents the legitimate client controls.

**Files:** `exploit.py`, `QUICKSTART.md`, `car-game-connect`, `game_output.txt`

---

### Dangling

Git forensics. The `snackbot` repository had its refs and reflog cleaned, but
unreachable objects remained. `git fsck --unreachable` surfaces three dangling
commits; the message *"oops left the real flag in here"* points at the right one.

```bash
cd snackbot
git fsck --unreachable
git show 80fe9e7
```

**Flag:** `TUCTF{y0u_f0und_th3_d4ngl1ng_c0mm1t}`

**Files:** `SOLUTION.md`, `snackbot/`, `snackbot.tar.gz`

---

### DYNO DAY

Automotive challenge artifacts. `vcar.dbc` is a CAN DBC describing cockpit,
engine, transmission, ABS, and world simulators (pedals, steering, RPM, torque,
coolant, etc.).

**Files:** `vcar.dbc`

---

### Faulty archive

Crypto challenge built on **shared-prime RSA**. The decommissioned archive left
two public keys that share a factor: `archive/public.pem` (purged key) and a
second modulus recovered from a base64 payload in `archive/portal.log`
(`key-archive-03`, retained for audit). Because `gcd(n1, n2) > 1`, we can
recover the shared prime, factor `n1 = p·q`, derive the private exponent, and
decrypt `flag.enc`.

**Flag:** `TUCTF{W@tch_Out_f0r_Th3_Backup}`

**Files:** `archive/` (`public.pem`, `portal.log`, `flag.enc`, `archive.b64`), `flag.txt`

---

### Fresh Coat

A mirrored PHP site for the "Rusty Rivets Robotics Club." Hints include a
`/llms.txt` reference, a hidden member roster link (`members/roster.php`), and a
`?p=` page router. Includes several captured page variants.

**Files:** `99997885c4577a58.instances.tuctf.com/` (`index*.html`,
`print*.html`, `members/roster.php`, assets)

---

### Magic Star

Image/steganography challenge. The provided image was analyzed and the recovered
flag is saved alongside it.

**Flag:** `TUCTF{m@g1c_byt3s}`

**Files:** `your_did_it.jpg`, `your_did_it_fixed.png`, `flag.txt`

---

### Ordering

Network forensics on `dns_stuff.pcap`. Five DNS queries to `*.ordering.com`
carry hex-encoded 8-character chunks of the flag as subdomain labels. The DNS
**source ports** encode the ordering of the chunks.

**Flag:** `TUCTF{wow_d0n1_yo3_l0V3_w1R3s@rk}`

| Source port | Decoded chunk |
|-------------|---------------|
| `0x4388` | `TUCTF{wo` |
| `0x6825` | `w_d0n1_y` |
| `0xcb74` | `o3_l0V3_` |
| `0xe077` | `w1R3s@rk` |
| response | `}` |

**Files:** `dns_stuff.pcap`, `solution.md`

---

### Print Bait Ooh Ha Ha!

Misc/3D-printing challenge artifacts: grayscale renders of printed models and
flag plates (`elrond_flag.png`, `hailmary_flag.png`, `hsg_flag.png`,
`hsg_flag_solid.png`) alongside printer renders (`benchy_render.png`,
`rocky_render.png`).

**Files:** the PNG renders in the challenge folder.

---

### Salt Shed

Pwn challenge. `salt_shed` is a 64-bit PIE ELF with full RELRO, NX, and a stack
canary. It has two bugs in the "salt shed" order board:

1. **Format string** — `show_board` calls `printf(entry->name)`.
2. **Signed length check bypass** — `write_note` rejects lengths `> 0x40` but
   accepts negative lengths, causing a stack buffer overflow in `read_note`.

The exploit leaks the PIE base and canary (`%9$p.%29$p`), then overflows the
note buffer to return into the otherwise-unused `open_gate`
(`PIE + 0x11c9`), which prints `SHED_FLAG`.

**Flag:** `TUCTF{s4lt_th3_r04ds_n0t_th3_st4ck_24705c4c}`

**Files:** `solve/final_exploit.py`, `solve/exploit_remote_pos31.py`,
`solve/exploit_local.py`, `solve/scan.py`, `solve/README.md`, plus scan and run
outputs.

---

### Snow Day

Automotive/reverse-engineering tooling. The scripts connect to a terminal-based
car interface, render the ANSI screen to PNG (`render.py`, `probe.py`), and run
targeted tests for commands, collision, fuel, map steering, radio, and data
transfer. Captured sessions are stored as `raw_d*.bin` / `screen_d*.png`.

**Files:** `probe.py`, `render.py`, `test_*.py`, `raw_d*.bin`, `map_grid.json`

---

### Supply Drop

Software-supply-chain challenge. `my-app` is a tiny Node.js app whose only
dependency is `axios`, installed from an internal npm mirror. The point is to
inspect what the mirror's packages actually do at install time.

```bash
npm install --registry <connection-info-URL>
npm start
```

Install in a disposable container/VM — package install scripts run arbitrary
code.

**Files:** `supply-drop/my-app/index.js`, `package.json`, `README.md`,
`supply-drop.zip`

---

### Very Loveable

Reverse-engineering challenge distributed as a Windows executable
(`very-loveable.exe`). The binary is retained for static/dynamic analysis.

**Files:** `very-loveable.exe`

---

### Vice city circuit

Automotive/CAN challenge with a racing client and a virtual CAN bus.

```bash
./car-game-connect HOST --bus udp
./vcar dump                     # candump-style view
./vcar send 7E0#0322F190        # cansend-style frame
./vcar uds engine info          # decoded UDS request
./vcar uds 7e3 22 F197          # arbitrary ECU
```

The virtual bus is UDP multicast on loopback (`239.255.67.65:47000`). Frames on
the bus mark the car as "tuned", keeping its laps off the leaderboard. The folder
also contains a DBC (`vcar.dbc`) and an engine firmware blob
(`engine-1.1.0.vfw`, header `VCFWENGINE 1.1.0`).

**Files:** `QUICKSTART.md`, `car-game-connect`, `vcar`, `vcar.dbc`,
`engine-1.1.0.vfw`, `unlock`

---

## Running the tooling

Most solve scripts are Python 3 and expect the original challenge servers to be
reachable (domains such as `chal.tuctf.com` / `*.instances.tuctf.com` are no
longer live). Useful dependencies:

- `pyte` — terminal emulation for the car-game clients
- `pwntools` — Salt Shed exploit scripts
- `python-can` / `can-utils` — CAN tooling
- `scapy` / Wireshark — pcap analysis
- Node.js + npm — Supply Drop

Example:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pyte pwntools scapy
```

## Repository conventions

- Each challenge directory is self-contained.
- `SOLUTION.md`, `solution.md`, and `solve/README.md` hold the writeup where one
  exists.
- `flag.txt` / captured output files hold recovered flags and exploit output.
- `.andromity/` directories are local tooling metadata and are not part of any
  challenge.
- `.aider*` files are assistant history and are ignored by `.gitignore`.
# TUCTF26
