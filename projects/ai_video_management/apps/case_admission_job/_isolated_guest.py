"""Single-use Linux guest. The controller supplies this exact source over stdin."""
import ctypes
import hashlib
import http.client
import json
import os
from pathlib import Path
import resource
import signal
import socket
import subprocess
import sys
import time


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def call(*args):
    subprocess.run(args, check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=10)


def drop_privileges():
    libc = ctypes.CDLL(None, use_errno=True)
    # NO_NEW_PRIVS, then clear effective, permitted and inheritable capabilities.
    require(libc.prctl(38, 1, 0, 0, 0) == 0, "no_new_privs")
    header = (ctypes.c_uint * 2)(0x20080522, 0)
    require(libc.capset(header, (ctypes.c_uint * 6)()) == 0, "capset")
    require(libc.prctl(39, 0, 0, 0, 0) == 1, "unexpected privileges")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def python_check(request, env):
    import errno
    sec = ctypes.CDLL("libseccomp.so.2")
    sec.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(sec.seccomp_init(0x00050000 | errno.EPERM))
    require(ctx.value, "seccomp_init")
    for name in "write exit exit_group brk mmap munmap mremap mprotect madvise futex clock_gettime rt_sigreturn getpid".split():
        nr = sec.seccomp_syscall_resolve_name(name.encode())
        require(nr >= 0 and sec.seccomp_rule_add(ctx, 0x7fff0000, nr, 0) == 0, name)
    os.chroot("/tmp")
    os.chdir("/")
    require(not os.listdir("/"), "nonempty root")
    drop_privileges()
    resource.setrlimit(resource.RLIMIT_AS, (128 << 20, 128 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    require(sec.seccomp_load(ctx) == 0, "seccomp_load")
    for action in (lambda: os.open("/", os.O_RDONLY), socket.socket):
        try:
            action()
        except PermissionError as exc:
            require(exc.errno == errno.EPERM, "unexpected sandbox response")
        else:
            raise RuntimeError("sandbox probe did not block")
    env.update(root="empty", seccomp="allowlist", file_probe="denied", socket_probe="denied")
    require(digest(request["rule"].encode()) == "625afbdf353a73c24d65ebf688b6e37e7ee373259fa800bb3a31679e9f4ab4af",
            "unexpected Python function")
    data = request["packet"]
    catalog = {}
    for key, role in data["permissions"]:
        catalog.setdefault(str(key), set()).add(role)
    refs = [(str(key), role) for key, role in data["submitted"]]
    namespace = {}
    exec(compile(request["rule"], "<production>", "exec"), namespace)
    return {"accepted": namespace["accepts"](catalog, refs)}


def bind(src, dst):
    src = Path(src)
    require(not src.is_symlink(), "unexpected link")
    dest = Path("/tmp") / dst.lstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        dest.mkdir(exist_ok=True)
    else:
        dest.touch()
    call("mount", "--bind", str(src), str(dest))
    call("mount", "-o", "remount,bind,ro,nosuid", str(dest))


def prepare_model(model):
    require(model == "deepseek-r1:latest", "unsupported model")
    base = Path("/usr/share/ollama/.ollama/models")
    rel = "manifests/registry.ollama.ai/library/" + model.replace(":", "/")
    manifest = (base / rel).read_bytes()
    info = json.loads(manifest)
    bind(base / rel, "models/" + rel)
    for layer in [info["config"], *info["layers"]]:
        algo, value = layer["digest"].split(":")
        require(algo == "sha256" and len(value) == 64 and value == bytes.fromhex(value).hex(), "model digest")
        blob = "blobs/sha256-" + value
        bind(base / blob, "models/" + blob)
        with (Path("/tmp/models") / blob).open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == value, "model blob mismatch")
    for path in ["/usr/local/bin/ollama", "/usr/local/lib/ollama", "/usr/lib/x86_64-linux-gnu",
                 "/usr/lib64", "/proc", "/dev/null", "/dev/urandom"]:
        bind(path, path)
    os.symlink("usr/lib", "/tmp/lib")
    os.symlink("usr/lib64", "/tmp/lib64")
    os.mkdir("/tmp/tmp")
    os.mkdir("/tmp/home")
    call("ip", "link", "set", "lo", "up")
    os.chroot("/tmp")
    os.chdir("/")
    drop_privileges()
    require(not any(Path(p).exists() for p in ("/mnt", "/workspace", "/home/dalu", "/run", "/sys")), "host path")
    return digest(manifest)


def local_http(method, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=140)
    try:
        conn.request(method, path, body=body, headers={"Content-Type": "application/json"})
        res = conn.getresponse()
        data = res.read(1 << 20)
        require(res.status == 200 and len(data) < 1 << 20, f"local inference HTTP {res.status}: {data[:200]!r}")
        return json.loads(data)
    finally:
        conn.close()


def infer(request, env):
    model = request["model"]
    socket.getaddrinfo("127.0.0.1", 11434)  # Load encodings before chroot.
    fingerprint = prepare_model(model)
    require(fingerprint == request["manifest"], "unexpected model version")
    with open("/usr/local/bin/ollama", "rb") as engine:
        env["binary"] = hashlib.file_digest(engine, "sha256").hexdigest()
    env.update(root="runtime-only", manifest=fingerprint, tools=False, history=False)
    with open("/tmp/service.log", "wb") as log:
        process = subprocess.Popen(["/usr/local/bin/ollama", "serve"], stdin=subprocess.DEVNULL,
            stdout=log, stderr=log, env={"HOME": "/home", "PATH": "/usr/local/bin", "OLLAMA_MODELS": "/models",
            "OLLAMA_HOST": "127.0.0.1:11434", "OLLAMA_NO_CLOUD": "1", "OLLAMA_NUM_PARALLEL": "1"})
        try:
            for _ in range(120):
                require(process.poll() is None, "local inference failed to start")
                try:
                    env["engine"] = local_http("GET", "/api/version")["version"]
                    break
                except ConnectionRefusedError:
                    time.sleep(0.1)
            else:
                raise RuntimeError("local inference not ready")
            require(any(m["digest"] == fingerprint and m["name"] == model
                        for m in local_http("GET", "/api/tags")["models"]), "model not loaded locally")
            raw = local_http("POST", "/api/generate", request["wire"].encode("utf8"))
            require(raw.get("done") is True and raw.get("model") == model, "incomplete inference")
            raw.pop("context", None)
            raw.pop("thinking", None)
            return raw
        except Exception:
            print(Path("/tmp/service.log").read_text(errors="replace")[-1100:], file=sys.stderr)
            raise
        finally:
            process.kill()
            process.wait(timeout=5)


def run():
    signal.alarm(185)
    request = json.load(sys.stdin)
    require(os.getpid() == 1 and socket.if_nameindex() == [(1, "lo")], "namespace isolation missing")
    ns = {k: os.readlink("/proc/self/ns/" + k) for k in ("user", "pid", "mnt", "net", "ipc", "uts")}
    require(all(ns[k] != request["outer"][k] for k in ns), "shared namespace")
    os.chdir("/")
    os.closerange(3, 65536)
    call("mount", "-t", "tmpfs", "-o", "size=128m,nosuid", "tmpfs", "/tmp")
    env = {"namespaces": ns, "network": "private", "python": sys.version.split()[0],
           "no_new_privs": True, "capabilities": 0}
    nonce = request.pop("nonce")
    request.pop("outer")
    payload = json.dumps(request, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    receipt = {"nonce": nonce, "request": digest(payload), "environment": env}
    if request["kind"] == "python":
        receipt["raw"] = python_check(request, env)
    elif request["kind"] == "llm":
        receipt["raw"] = infer(request, env)
    else:
        raise RuntimeError("unsupported runner")
    receipt["binding"] = digest(json.dumps(receipt, sort_keys=True, ensure_ascii=False,
                                             allow_nan=False, separators=(",", ":")).encode())
    print(json.dumps(receipt, ensure_ascii=True, allow_nan=False), flush=True)


run()
