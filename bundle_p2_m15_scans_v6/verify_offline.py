"""Offline check of this folder: files first, then all tables, documents and claims.
This entry script needs the standard library only. The checks need Python 3.10+, numpy and scipy.
Usage:
  python -I -B verify_offline.py [--pin SHA256_OF_SHA256SUMS.txt] [--check-manifest-only]

Order of work:
1. Check the lexical bundle root and every ancestor component for symlinks / Win32 reparse
   points BEFORE resolving paths.
2. Verify SHA256SUMS.txt (strict LF, sorted unique ASCII paths, exact pin if given),
   verify every file and directory in the tree (regular single-link st_nlink == 1,
   zero symlinks/reparse points, zero NTFS alternate data streams with conservative
   stream-enumeration error handling, exact literal case-sensitive names, fail-closed
   directory walk, zero __pycache__/.pyc/.pyo caches, zero extra/empty folders, and
   total sealed bundle size strictly below 40,000,000 bytes).
3. Copy the verified payload bytes from memory (hashing the exact copied buffer) AND write
   the already-verified manifest bytes directly to a private temporary directory, then
   re-verify the private copy's complete inventory against the verified manifest digest.
4. Execute code/checks.py inside the private verified copy with single-threaded BLAS.

Trust boundary: a script cannot vouch for its own initial bytes. For external custody,
verify the SHA-256 of SHA256SUMS.txt against an external pin and verify the SHA-256 of
verify_offline.py against its line in SHA256SUMS.txt before invoking this script.
"""
import sys
import os
import re
import stat
import hashlib
import tempfile
import shutil
import subprocess

LIST = 'SHA256SUMS.txt'
MAX_BUNDLE_BYTES = 40_000_000
RAW_FILE = __file__
RAW_ROOT = os.path.dirname(os.path.abspath(RAW_FILE))
MANIFEST_RE = re.compile(
    r'([0-9a-f]{64})  ([A-Za-z0-9_][A-Za-z0-9_.\-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.\-]*)*)'
)
ASCII_NAME_RE = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.\-]*$')
FORBIDDEN_EXTS = ('.pyc', '.pyo')


def stop(why):
    print('FAIL  ' + why, flush=True)
    print('RESULT: FAIL, nothing from the bundle was executed', flush=True)
    sys.exit(1)


def options(argv):
    pin = None
    manifest_only = False
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == '--pin' and pin is None and i + 1 < len(argv):
            i += 1
            pin = argv[i].lower()
        elif arg == '--check-manifest-only' and not manifest_only:
            manifest_only = True
        else:
            print(__doc__, flush=True)
            stop(f'unknown or repeated option {arg!r}')
        i += 1
    if pin is not None and not re.fullmatch(r'[0-9a-f]{64}', pin):
        stop('the pin is not a 64-hex SHA-256 value')
    return pin, manifest_only


def _is_reparse(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, 'st_file_attributes', 0) & 0x400)


def check_lexical_ancestors(path):
    """Reject symlinks or Win32 reparse points on path itself or any lexical ancestor BEFORE resolve."""
    cur = os.path.abspath(path)
    seen = set()
    while cur and cur not in seen:
        seen.add(cur)
        try:
            st = os.lstat(cur)
        except OSError as exc:
            return f'cannot lstat ancestor {cur!r}: {exc}'
        if _is_reparse(st):
            return f'symlink or reparse point in path or ancestor: {cur}'
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return None


def list_ntfs_alternate_streams(path):
    """On Windows, enumerate NTFS streams via FindFirstStreamW and return any non-default streams.
    Conservative error handling: only ERROR_HANDLE_EOF (38) is treated as normal end-of-stream;
    any other Win32 error code (including 87) is reported as a stream enumeration error."""
    if os.name != 'nt':
        return []
    import ctypes
    from ctypes import wintypes

    class WIN32_FIND_STREAM_DATA(ctypes.Structure):
        _fields_ = [
            ('StreamSize', ctypes.c_longlong),
            ('cStreamName', wintypes.WCHAR * 296),
        ]

    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    k32.FindFirstStreamW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
    k32.FindFirstStreamW.restype = wintypes.HANDLE
    k32.FindNextStreamW.argtypes = [wintypes.HANDLE, ctypes.c_void_p]
    k32.FindNextStreamW.restype = wintypes.BOOL
    k32.FindClose.argtypes = [wintypes.HANDLE]
    k32.FindClose.restype = wintypes.BOOL

    INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
    ERROR_HANDLE_EOF = 38

    data = WIN32_FIND_STREAM_DATA()
    h = k32.FindFirstStreamW(os.path.abspath(path), 0, ctypes.byref(data), 0)
    if h == INVALID_HANDLE_VALUE:
        err = ctypes.get_last_error()
        if err == ERROR_HANDLE_EOF:
            return []
        return [f'<stream_enum_error:{err}>']
    extra = []
    try:
        while True:
            name = data.cStreamName
            if name and name != '::$DATA':
                extra.append(name)
            if not k32.FindNextStreamW(h, ctypes.byref(data)):
                err = ctypes.get_last_error()
                if err != ERROR_HANDLE_EOF:
                    extra.append(f'<stream_next_error:{err}>')
                break
    finally:
        k32.FindClose(h)
    return extra


def check_plain_file(path, rel):
    try:
        st = os.lstat(path)
    except OSError as exc:
        return f'cannot lstat file {rel}: {exc}', 0
    if _is_reparse(st) or not stat.S_ISREG(st.st_mode):
        return f'link or non-regular file: {rel}', 0
    if st.st_nlink != 1:
        return f'hard-linked file (st_nlink={st.st_nlink}): {rel}', 0
    streams = list_ntfs_alternate_streams(path)
    if streams:
        return f'named NTFS alternate data stream or stream error on {rel}: {streams[:3]}', 0
    return None, st.st_size


def check_plain_dir(path, rel):
    try:
        st = os.lstat(path)
    except OSError as exc:
        return f'cannot lstat dir {rel}: {exc}'
    if _is_reparse(st) or not stat.S_ISDIR(st.st_mode):
        return f'link or non-directory: {rel}'
    streams = list_ntfs_alternate_streams(path)
    if streams:
        return f'named NTFS alternate data stream or stream error on dir {rel}: {streams[:3]}'
    return None


def body(path):
    with open(path, 'rb') as f:
        return f.read()


def inventory(root, pin=None):
    """Returns (error_or_None, {relpath: sha256_hex}, verified_manifest_bytes)."""
    anc_err = check_lexical_ancestors(root)
    if anc_err:
        return anc_err, {}, b''
    dir_err = check_plain_dir(root, '.')
    if dir_err:
        return dir_err, {}, b''

    try:
        top_names = os.listdir(root)
    except OSError as exc:
        return f'cannot list root directory: {exc}', {}, b''
    if LIST not in top_names:
        return f'{LIST} is missing (exact case required)', {}, b''

    manifest_path = os.path.join(root, LIST)
    m_err, _ = check_plain_file(manifest_path, LIST)
    if m_err:
        return m_err, {}, b''
    try:
        raw = body(manifest_path)
    except OSError as exc:
        return f'cannot read {LIST}: {exc}', {}, b''

    if pin is not None and hashlib.sha256(raw).hexdigest() != pin:
        return 'the file list does not have the given pin', {}, b''
    if b'\r' in raw or not raw.endswith(b'\n'):
        return f'{LIST} has unexpected line ends', {}, b''
    try:
        decoded = raw.decode('ascii')
    except UnicodeDecodeError:
        return f'{LIST} contains non-ASCII bytes', {}, b''

    want = {}
    names = []
    for line in decoded.split('\n')[:-1]:
        m = MANIFEST_RE.fullmatch(line)
        if not m:
            return f'bad line in {LIST}: {line[:80]!r}', {}, b''
        rel = m.group(2)
        segs = rel.split('/')
        if any(seg in ('.', '..', '__pycache__') for seg in segs):
            return f'forbidden path segment in {LIST}: {rel!r}', {}, b''
        if rel.lower().endswith(FORBIDDEN_EXTS):
            return f'forbidden compiled bytecode entry in {LIST}: {rel!r}', {}, b''
        want[rel] = m.group(1)
        names.append(rel)
    if len({n.lower() for n in names}) != len(names) or names != sorted(names):
        return f'names in {LIST} are doubled, case-colliding, or not sorted', {}, b''
    if LIST in want:
        return f'{LIST} must not list itself', {}, b''

    expected_dirs = {''}
    for rel in want:
        parts = rel.split('/')[:-1]
        cur = ''
        for seg in parts:
            cur = f'{cur}/{seg}' if cur else seg
            expected_dirs.add(cur)

    have_files = []
    have_dirs = {''}
    total_bytes = 0

    def _walk_err(exc):
        raise exc

    try:
        for d, dirs, files in os.walk(root, topdown=True, onerror=_walk_err, followlinks=False):
            rel_d = '' if d == root else os.path.relpath(d, root).replace(os.sep, '/')
            if rel_d:
                have_dirs.add(rel_d)
            for dn in list(dirs):
                if not ASCII_NAME_RE.fullmatch(dn) or dn == '__pycache__':
                    return f'forbidden or non-ASCII directory name: {rel_d + "/" if rel_d else ""}{dn}', {}, b''
                q = os.path.join(d, dn)
                rel_q = f'{rel_d}/{dn}' if rel_d else dn
                e = check_plain_dir(q, rel_q)
                if e:
                    return e, {}, b''
            for fn in files:
                if not ASCII_NAME_RE.fullmatch(fn):
                    return f'non-ASCII filename: {rel_d + "/" if rel_d else ""}{fn}', {}, b''
                if fn.lower().endswith(FORBIDDEN_EXTS):
                    return f'forbidden bytecode file: {rel_d + "/" if rel_d else ""}{fn}', {}, b''
                q = os.path.join(d, fn)
                rel_q = f'{rel_d}/{fn}' if rel_d else fn
                e, sz = check_plain_file(q, rel_q)
                if e:
                    return e, {}, b''
                total_bytes += sz
                have_files.append(rel_q)
            if not dirs and not files and d != root:
                return f'empty folder: {rel_d}', {}, b''
    except OSError as exc:
        return f'directory walk failed: {exc}', {}, b''

    if total_bytes >= MAX_BUNDLE_BYTES:
        return f'bundle size {total_bytes} bytes meets or exceeds release limit {MAX_BUNDLE_BYTES}', {}, b''

    if len({f.lower() for f in have_files}) != len(have_files):
        return 'case-colliding filenames found in tree', {}, b''

    extra_dirs = sorted(have_dirs - expected_dirs)
    missing_dirs = sorted(expected_dirs - have_dirs)
    if extra_dirs or missing_dirs:
        return f'directory mismatch: extra={extra_dirs[:3]}, missing={missing_dirs[:3]}', {}, b''

    extra_files = sorted(set(have_files) - set(want) - {LIST})
    missing_files = sorted(set(want) - set(have_files))
    if extra_files or missing_files:
        return f'extra files {extra_files[:3]}, missing files {missing_files[:3]}', {}, b''

    return None, want, raw


def snapshot(root, want, manifest_bytes, to):
    """Copy verified payload bytes from memory (re-checking file attributes & SHA-256),
    write the ALREADY-VERIFIED manifest_bytes (never reopening source manifest),
    then re-verify the complete private inventory."""
    total_copied = len(manifest_bytes)
    for rel, expected_sha in want.items():
        src = os.path.join(root, *rel.split('/'))
        e, _ = check_plain_file(src, rel)
        if e:
            return e
        try:
            buf = body(src)
        except OSError as exc:
            return f'cannot read {rel}: {exc}'
        total_copied += len(buf)
        if total_copied >= MAX_BUNDLE_BYTES:
            return f'copied payload bytes {total_copied} meets or exceeds limit {MAX_BUNDLE_BYTES}'
        if hashlib.sha256(buf).hexdigest() != expected_sha:
            return f'{rel} does not have the listed SHA-256'
        dst = os.path.join(to, *rel.split('/'))
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, 'wb') as f:
                f.write(buf)
        except OSError as exc:
            return f'cannot write private copy {rel}: {exc}'
    dst_manifest = os.path.join(to, LIST)
    try:
        with open(dst_manifest, 'wb') as f:
            f.write(manifest_bytes)
    except OSError as exc:
        return f'cannot write private manifest {LIST}: {exc}'

    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    e_priv, want_priv, _ = inventory(to, pin=manifest_sha)
    if e_priv:
        return f'private snapshot inventory failed: {e_priv}'
    if want_priv != want:
        return 'private snapshot manifest map mismatch'
    for rel, expected_sha in want_priv.items():
        dst = os.path.join(to, *rel.split('/'))
        try:
            got_sha = hashlib.sha256(body(dst)).hexdigest()
        except OSError as exc:
            return f'cannot re-read private snapshot {rel}: {exc}'
        if got_sha != expected_sha:
            return f'private snapshot digest mismatch on {rel}'
    return None


def main(argv):
    pin, manifest_only = options(argv)
    e_self = check_lexical_ancestors(RAW_FILE)
    if e_self:
        stop(e_self)
    print('1. Files, before any bundle code runs', flush=True)
    e, want, manifest_bytes = inventory(RAW_ROOT, pin)
    if e:
        stop(e)
    if manifest_only:
        for rel, expected_sha in want.items():
            src = os.path.join(RAW_ROOT, *rel.split('/'))
            ef, _ = check_plain_file(src, rel)
            if ef:
                stop(ef)
            try:
                got_sha = hashlib.sha256(body(src)).hexdigest()
            except OSError as exc:
                stop(f'cannot read {rel}: {exc}')
            if got_sha != expected_sha:
                stop(f'{rel} does not have the listed SHA-256')
        print(
            f'PASS  {len(want)} files match {LIST}, none missing, none extra'
            + (', pin confirmed' if pin else ' (no pin given: consistency only)'),
            flush=True,
        )
        print('RESULT: PASS (manifest-only)', flush=True)
        return 0

    try:
        tmp = tempfile.mkdtemp(prefix='hdap_v3_verify_')
    except OSError as exc:
        stop(f'cannot create private temporary directory: {exc}')
    try:
        e = snapshot(RAW_ROOT, want, manifest_bytes, tmp)
        if e:
            stop(e)
        print(
            f'PASS  {len(want)} files match {LIST}, none missing, none extra, private copy verified'
            + (', pin confirmed' if pin else ' (no pin given: this proves consistency, not origin)'),
            flush=True,
        )
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith('PYTHON')}
        env.update(
            OPENBLAS_NUM_THREADS='1',
            OMP_NUM_THREADS='1',
            MKL_NUM_THREADS='1',
            NUMEXPR_NUM_THREADS='1',
            SOURCE_DATE_EPOCH='1798416000',
            PYTHONHASHSEED='0',
        )
        try:
            proc = subprocess.run(
                [sys.executable, '-I', '-B', '-W', 'error', os.path.join(tmp, 'code', 'checks.py')],
                env=env,
                cwd=tmp,
            )
            return proc.returncode
        except OSError as exc:
            stop(f'cannot launch isolated checks child: {exc}')
    finally:
        try:
            shutil.rmtree(tmp)
        except OSError:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
