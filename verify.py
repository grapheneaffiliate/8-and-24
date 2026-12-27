"""Cold replay of Why eight and twenty-four? Run python3 -IBS verify.py."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
import integrity
import dependencies
import witnesses
import paper
import proofs
import references
from integrity import require


def output(*cmd):
    return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, cwd=ROOT).strip()


def toolchain():
    version = output("lean", "--version")
    require(
        version.startswith("Lean (version 4.37.1,")
        and "6be762c4573d467cf3159beda61a8e74cc269a36" in version,
        "Expected Lean 4.37.1 release",
    )
    directory = Path(output("lean", "--print-prefix")).resolve() / "bin"
    for name in ("lean", "lake", "leanchecker"):
        require((directory / name).is_file(), "Missing tool " + name)
    return directory


def isolate(directory, home, temp, jobs):
    keep = {
        "http_proxy",
        "https_proxy",
        "no_proxy",
        "all_proxy",
        "ssl_cert_file",
        "ssl_cert_dir",
        "git_ssl_cainfo",
        "curl_ca_bundle",
        "requests_ca_bundle",
        "path",
        "lang",
        "lc_all",
        "term",
    }
    env = {k: v for k, v in os.environ.items() if k.lower() in keep}
    bins = [str(directory)] + [p for p in env["PATH"].split(os.pathsep) if os.path.isabs(p)]
    home.mkdir()
    temp.mkdir()
    env.update(
        PATH=os.pathsep.join(bins),
        HOME=str(home),
        TMPDIR=str(temp),
        TZ="UTC",
        GIT_TERMINAL_PROMPT="0",
        GIT_CONFIG_NOSYSTEM="1",
        LEAN_NUM_THREADS=str(jobs),
        PYTHONDONTWRITEBYTECODE="1",
        NO_COLOR="1",
        LC_ALL="C.UTF-8",
    )
    os.environ.clear()
    os.environ.update(env)
    tempfile.tempdir = str(temp)


def system_report(jobs):
    print(
        "PLATFORM", platform.system(), platform.release(), platform.machine(), platform.libc_ver()
    )
    print("CPUs visible", os.cpu_count(), "jobs", jobs)
    if shutil.which("lscpu"):
        for line in output("lscpu").splitlines():
            if line.split(":")[0] in (
                "Model name",
                "Core(s) per socket",
                "Thread(s) per core",
                "Socket(s)",
            ):
                print(line)
    if hasattr(os, "sysconf"):
        print(
            "Physical memory reported in bytes",
            os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"),
        )
    group = Path(os.sep) / "sys" / "fs" / "cgroup"
    for name in ("cpu.max", "memory.max"):
        if (group / name).is_file():
            print("Resource limit", name, (group / name).read_text().strip())
    print("Python", sys.version)
    for cmd in [
        ("git", "--version"),
        ("lean", "--version"),
        ("lake", "--version"),
        ("pdflatex", "--version"),
        ("pdftotext", "-v"),
    ]:
        print(output(*cmd).splitlines()[0])
    print("leanchecker bundled with Lean", flush=True)



def main():
    start = time.monotonic()
    require(len(sys.argv) == 1 and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and not sys.flags.optimize and __debug__,
            "Run python3 -IBS verify.py without options")
    require(sys.version_info >= (3, 10), "Python 3.10 or newer required")
    jobs = int(os.environ.get("CHECK_JOBS", "2"))
    require(jobs > 0, "CHECK_JOBS must be positive")
    directory = toolchain()
    integrity.verify(ROOT)
    modules, expected = proofs.inventory(ROOT)
    proofs.self_test(expected)
    references.verify(ROOT)
    witnesses.main()
    with tempfile.TemporaryDirectory(prefix="why824-") as tmp:
        scratch = Path(tmp).resolve()
        require(not scratch.is_relative_to(ROOT), "Set TMPDIR outside the source tree")
        project = scratch / "project"
        isolate(directory, scratch / "home", scratch / "temp", jobs)
        system_report(jobs)
        shutil.copytree(ROOT, project, ignore=shutil.ignore_patterns(".git"))
        integrity.verify(project)
        with ThreadPoolExecutor(max_workers=2) as work:
            pin = work.submit(dependencies.prepare, project)
            pdf = work.submit(paper.verify, project, scratch)
            pdf.result()
            pin.result()
        objects = proofs.build(project, modules, expected)
        env = proofs.environment(project, objects)
        proofs.negatives(ROOT, project, env)
        proofs.kernel(project, modules, env)
        dependencies.check_dependencies(project)
    integrity.verify(ROOT)
    print("PASS Why eight and twenty-four? Full replay in",
          round(time.monotonic() - start, 2), "seconds", flush=True)


if __name__ == "__main__":
    main()
