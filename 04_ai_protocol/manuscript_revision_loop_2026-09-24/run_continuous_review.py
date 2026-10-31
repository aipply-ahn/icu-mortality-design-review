#!/usr/bin/env python3
"""Sequential, stoppable Hermes review -> Codex revision controller (Linux)."""
import argparse
import ctypes
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / 'planning/continuous_review'
STOP = STATE / 'STOP'
child = None
stopping = False


def open_process_fd(pid):
    if hasattr(os, 'pidfd_open'):
        return os.pidfd_open(pid)
    # libc exposes pidfd_open even when the Python os module does not.
    libc = ctypes.CDLL(None, use_errno=True)
    if hasattr(libc, 'pidfd_open'):
        fn = libc.pidfd_open
        fn.argtypes = [ctypes.c_int, ctypes.c_uint]
        fn.restype = ctypes.c_int
        fd = fn(pid, 0)
    else:
        if os.uname().machine not in ('x86_64', 'aarch64'):
            raise RuntimeError('Unsupported architecture for pidfd fallback')
        libc.syscall.restype = ctypes.c_long
        fd = libc.syscall(ctypes.c_long(434), ctypes.c_int(pid), ctypes.c_uint(0))
    if fd < 0:
        error = ctypes.get_errno()
        if error == errno.ESRCH:
            raise ProcessLookupError(error, os.strerror(error))
        raise OSError(error, os.strerror(error))
    return fd


def stamp():
    return datetime.now(timezone.utc).isoformat()


def status(phase, **extra):
    value = {'updated_at': stamp(), 'controller_pid': os.getpid(), 'phase': phase, **extra}
    temp = STATE / 'status.tmp'
    temp.write_text(json.dumps(value, indent=2))
    temp.replace(STATE / 'status.json')
    print(json.dumps(value), flush=True)


def on_stop(signum, frame):
    global stopping
    stopping = True
    if child is not None and child.poll() is None:
        os.killpg(child.pid, signal.SIGTERM)


def run_stage(argv, log, phase, iteration):
    global child
    if STOP.exists() or stopping:
        return 130
    with log.open('wb') as output:
        child = subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL,
                                 stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        status(phase, iteration=iteration, child_pid=child.pid, log=str(log))
        while True:
            try:
                code = child.wait(timeout=5)
                child = None
                return code
            except subprocess.TimeoutExpired:
                if STOP.exists() or stopping:
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
                    child = None
                    return 130


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--after-pid', type=int)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        assert ROOT.is_dir()
        assert (ROOT / 'planning/CONTINUOUS_REVIEW_MISSION.md').is_file()
        import shutil
        assert shutil.which('hermes') and shutil.which('codex')
        descriptor = open_process_fd(os.getpid())
        os.close(descriptor)
        print('Controller prerequisites PASS')
        return 0
    STATE.mkdir(parents=True, exist_ok=True)
    lock = (STATE / 'controller.lock').open('a+')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('Another controller already owns the project', file=sys.stderr)
        return 2
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, on_stop)
    if args.after_pid:
        try:
            descriptor = open_process_fd(args.after_pid)
        except ProcessLookupError:
            descriptor = None
        if descriptor is not None:
            status('waiting_for_existing_round', existing_pid=args.after_pid)
            try:
                while not stopping and not STOP.exists():
                    if select.select([descriptor], [], [], 5)[0]:
                        break
            finally:
                os.close(descriptor)
    iteration = 0
    while not stopping and not STOP.exists():
        iteration += 1
        tag = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        round_dir = STATE / f'cycle_{tag}_{iteration}'
        round_dir.mkdir()
        decision = STATE / 'reviewer_decision.json'
        if decision.exists():
            decision.replace(round_dir / 'previous_decision.json')
        review_cmd = ['hermes', 'chat', '--oneshot', '--provider', 'openai-codex',
                      '-m', 'gpt-6-astra', '--max-turns', '100', '--run-budget', '2400',
                      '--query-file', str(ROOT / 'planning/CONTINUOUS_REVIEW_MISSION.md')]
        code = run_stage(review_cmd, round_dir / 'hermes.log', 'hermes_review', iteration)
        if code != 0:
            status('stopped' if code == 130 else 'review_error', exit_code=code, iteration=iteration)
            return code
        if not decision.exists():
            status('blocked', reason='Hermes returned no decision artifact', iteration=iteration)
            return 3
        item = json.loads(decision.read_text())
        if item.get('action') == 'target_reached':
            score = item.get('score')
            if isinstance(score, (int, float)) and score >= 90 and item.get('all_hard_gates_passed') is True:
                status('target_reached', decision=item, iteration=iteration)
                return 0
            status('blocked', reason='Unverified target score or hard gates', decision=item, iteration=iteration)
            return 3
        if item.get('action') != 'implement':
            status('blocked', decision=item, iteration=iteration)
            return 0
        prompt = ROOT / '프롬프트.txt'
        if not prompt.is_file():
            status('blocked', reason='Implementation prompt missing', iteration=iteration)
            return 3
        original = prompt.read_bytes()
        (round_dir / 'implementation_prompt.txt').write_bytes(original)
        digest = hashlib.sha256(original).hexdigest()
        instruction = ('Read root 프롬프트.txt and execute it completely. The Hermes reviewer has prepared this round. '
                       'Read planning/CONTINUOUS_REVIEW_MISSION.md for user requirements, but do NOT perform reviewer '
                       'outputs or edit controller state/mission/code. Preserve pre-edit archive and hashes, implement '
                       'scientific and presentation fixes, build and visually verify PDFs, write implementation record, '
                       'move applied prompt unchanged to 프롬프트/ using established naming. Do not launch other agents '
                       'or controllers. No external messages, publication, fabricated evidence or human sign-off. '
                       'Work only in this project. If incomplete, record PARTIAL and actionable blockers.')
        command = ['codex', 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write',
                   '-o', str(round_dir / 'codex_result.txt'), instruction]
        code = run_stage(command, round_dir / 'codex.log', 'codex_implementation', iteration)
        status('cycle_completed' if code == 0 else ('stopped' if code == 130 else 'implementation_error'),
               iteration=iteration, exit_code=code, prompt_sha256=digest, decision=item)
        if code != 0:
            return code
    status('stopped', iteration=iteration)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
