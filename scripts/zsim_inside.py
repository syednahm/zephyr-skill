"""The part of zsim that runs inside the container. Start it through zsim."""
import hashlib, json, pathlib, re, signal, socket, subprocess, sys, threading, time

HERE = pathlib.Path(__file__).resolve().parent
job = json.loads(sys.argv[1])
pathlib.Path("/cache/home/.cache").mkdir(parents=True, exist_ok=True)  # Zephyr keeps its compiler checks there
BAD = re.compile(r"AddressSanitizer|runtime error:|ZEPHYR FATAL ERROR|PROJECT EXECUTION FAILED|ASSERTION FAIL|LeakSanitizer")
start = time.time()
lock = threading.Lock()


def say(who, text):
    with lock:
        print(f"{time.time() - start:6.1f}s {who:7}| {text}", flush=True)


def build():
    """Reuse the last build unless the settings changed. A small change then takes seconds."""
    app = job["app"]
    folder = pathlib.Path("/cache/build") / hashlib.sha256(app.encode()).hexdigest()[:12]
    confs = ([str(HERE / "zsim-image/native-net.conf")] if job["networking"] else []) + job["confs"]
    cmd = ["cmake", "-S", app, "-B", str(folder), "-GNinja", "-DBOARD=native_sim/native/64", "-DCONFIG_ASAN=y", "-DCONFIG_UBSAN=y",
           f"-DEXTRA_CONF_FILE={';'.join(confs)}", *job["cmake"]]
    stamp = folder / "zsim.stamp"
    want = json.dumps([job["image"], cmd, [pathlib.Path(c).read_text() for c in [*confs, app + "/CMakeLists.txt"]]])
    t = time.time()
    if not stamp.exists() or stamp.read_text() != want:
        subprocess.run(["rm", "-rf", str(folder)])
        step(cmd)
        stamp.write_text(want)
    step(["ninja", "-C", str(folder)])
    print(f"Built for native_sim in {time.time() - t:.0f} s", flush=True)
    return folder


def step(cmd):
    done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if done.returncode:
        lines = done.stdout.splitlines()
        first = next((i for i, l in enumerate(lines) if re.search(r"(?<!-W)error:|Error at|undefined reference|multiple definition", l)), max(0, len(lines) - 25))
        if any("kconfig.cmake" in l for l in lines[first:]):  # Kconfig gives its reason earlier, as a warning
            lines = [l for l in lines if re.search(r"\S: warning: |^(warning|error): ", l)]
            first = 0
        print("\n".join(l[:300] for l in lines[first:first + 12]))
        sys.exit("zsim: the build failed")


def value(folder, name):
    found = re.search(rf'^CONFIG_{name}="?([^"\n]*)', (folder / "zephyr/.config").read_text(), re.M)
    return found.group(1) if found else ""


class Broker:
    def __init__(self):
        conf = "listener 1883 0.0.0.0\nallow_anonymous true\npersistence false\nuser root\n"
        f = job["files"]
        if f:
            conf += f"listener 8883 0.0.0.0\ncafile {f['ca']}\ncertfile {f['cert']}\nkeyfile {f['key']}\nrequire_certificate {'true' if job['client_cert'] else 'false'}\n"
        pathlib.Path("/tmp/m.conf").write_text(conf)
        self.on = False

    def up(self):
        self.p = subprocess.Popen(["mosquitto", "-c", "/tmp/m.conf"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        threading.Thread(target=self.log, args=(self.p,), daemon=True).start()
        # Listen for messages within milliseconds of the broker opening, or what the app sends first would go unseen.
        while socket.socket().connect_ex(("127.0.0.1", 1883)):
            if self.p.poll() is not None:
                sys.exit("zsim: the broker did not start")
            time.sleep(0.002)
        self.sub = subprocess.Popen(["mosquitto_sub", "-t", "#", "-F", "%t\t%x"], stdout=subprocess.PIPE, text=True)
        threading.Thread(target=self.show, args=(self.sub,), daemon=True).start()
        time.sleep(0.3)
        self.on, self.frozen = True, False

    def down(self):
        self.on = False
        self.sub.kill()
        self.p.kill() if self.frozen else self.p.terminate()
        self.p.wait()

    def freeze(self):
        self.frozen = True
        self.p.send_signal(signal.SIGSTOP)

    def log(self, p):
        for line in p.stdout:
            if re.search(r"rror|refused|not auth", line) and "unexpected eof" not in line:
                say("broker", re.sub(r"^\d+: ", "", line.strip()))

    def show(self, sub):
        for line in sub.stdout:
            topic, _, data = line.rstrip("\n").partition("\t")
            raw = bytes.fromhex(data)
            say("mqtt", f"{topic}  {raw.decode() if raw.isascii() and raw.decode().isprintable() else f'{len(raw)} bytes ' + raw.hex()}")

    def send(self, item):
        topic, _, text = item.partition("=")
        raw = bytes.fromhex(text[4:]) if text.startswith("hex:") else text.encode()
        subprocess.run(["mosquitto_pub", "-t", topic, "-s"], input=raw)


def run():
    folder = pathlib.Path(job["build"]) if job["arm"] else build()
    peer = value(folder, "NET_CONFIG_PEER_IPV4_ADDR")
    if job["arm"]:
        cmd = ["qemu-system-arm", "-M", "mps2-an521", "-cpu", "cortex-m33", "-m", "16", "-nographic", "-kernel", str(folder / "zephyr/zephyr.elf")]
        if job["networking"]:
            net = f",net={peer.rsplit('.', 1)[0]}.0/24,host={peer}" if peer else ""
            cmd += ["-nic", f"user,model=lan9118{net}"]
    else:
        cmd = [str(folder / "zephyr/zephyr.exe")]
        if job["broker"] and peer and not peer.startswith("127."):
            subprocess.run(["ip", "addr", "add", f"{peer}/32", "dev", "lo"], check=True)
    broker = Broker() if job["broker"] else None
    if broker:
        broker.up()
    global start
    start = time.time()
    events = []
    for item in job["send"]:
        at, _, rest = item.partition(":")
        events.append((float(at), lambda r=rest: broker.send(r)))
    if job["freeze"]:
        events.append((float(job["freeze"]), lambda: (say("zsim", "broker frozen"), broker.freeze())))
    if job["drop"]:
        at, length = map(float, job["drop"].split(":"))
        events += [(at, lambda: (say("zsim", "broker stopped"), broker.down())), (at + length, lambda: (broker.up(), say("zsim", "broker started")))]
    app = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    state = {"bad": False, "done": False, "quiet": False}

    def read():
        for line in app.stdout:
            line = re.sub(r"\x1b\[[0-9;]*[A-Za-z]|\r|uart:~\$ ", "", line).rstrip()
            # A memory error report runs to a hundred lines. The summary names the file and line.
            if line and not state["quiet"]:
                say("app", line[:400])
            state["quiet"] |= line.startswith("SUMMARY: AddressSanitizer")
            state["bad"] |= bool(BAD.search(line))
            if "PROJECT EXECUTION" in line:
                state["done"] = True

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    for at, act in sorted(events, key=lambda e: e[0]):
        while time.time() - start < at and app.poll() is None and not state["done"]:
            time.sleep(0.05)
        if app.poll() is None and not state["done"]:
            act()
    while time.time() - start < job["seconds"] and app.poll() is None and not state["done"]:
        time.sleep(0.05)
    early = app.poll()
    if early is None:
        app.send_signal(signal.SIGTERM)
        try:
            app.wait(5)
        except subprocess.TimeoutExpired:
            app.kill()
    reader.join(3)
    time.sleep(0.3)
    if early not in (None, 0):
        say("zsim", f"the app stopped by itself with status {early}")
    unfinished = value(folder, "ZTEST") == "y" and not state["done"]
    if unfinished:
        say("zsim", "the tests did not finish. One hangs, or needs a longer --seconds")
    bad = state["bad"] or unfinished or early not in (None, 0)
    print("RESULT: FAILED, see above" if bad else "RESULT: no crash, memory error or failed test", flush=True)
    return int(bad)


if "test" in job:
    roots = [a for f in job["test"] for a in ("-T", f)]
    code = subprocess.run(["python3", "zephyr/scripts/twister", "-p", "native_sim/native/64", *roots, "-O", "/tmp/twister", "-i",
                           "--enable-asan", "--enable-ubsan"]).returncode
    report = pathlib.Path("/tmp/twister/twister.json")
    suites = json.loads(report.read_text())["testsuites"] if report.exists() else []
    if not code and not any(s.get("status") == "passed" for s in suites):
        sys.exit("zsim: no test ran. Each suite needs a tests.yaml that allows native_sim/native/64")
    sys.exit(code)
sys.exit(run())
