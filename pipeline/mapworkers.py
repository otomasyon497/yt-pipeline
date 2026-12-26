"""The maps of an episode, several at a time (2026-12-26).

With a cold store the fifty-odd maps were made one after another: 14 minutes on a good day, close to an hour when the servers of heights and
aerial pictures are slow (Ozarks, second film), nearly all of it waiting. Here each map is made in a process of its own by maps.cached_block,
which lays the finished map into .cache/blocks. The loop in run.py then finds it there, in its usual order: a map that breaks here is simply
made again there, and its error is told from there.

Not imported by maps.py on purpose: the code of maps.py and of everything it imports is part of the key of the kept maps.
"""
import contextlib
import io
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path


def workers() -> int:
    """YTP_MAP_WORKERS, else four on GitHub's runners (4 processors, 16 GB; a map needs up to 2.2 GB) and one on the PC."""
    n = os.environ.get("YTP_MAP_WORKERS")
    return max(1, int(n)) if n else 4 if os.environ.get("GITHUB_ACTIONS") == "true" else 1


def whole_files() -> None:
    """Two processes may want the same file of the store (the world picture, a view that is used twice): every file is written beside its
    place and moved there in one go, so that nobody ever reads half of one."""
    import numpy as np
    from PIL import Image
    save, picture, data, text = np.save, Image.Image.save, Path.write_bytes, Path.write_text

    def beside(path) -> Path:  # numpy and PIL go by the ending: it stays
        return Path(path).with_name(f".{os.getpid()}_{Path(path).name}")

    def move(tmp: Path, path) -> None:
        for wait in (0.05, 0.2, 0.5, None):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:  # Windows: somebody is reading it this very moment
                if wait is None:
                    raise
                time.sleep(wait)

    def named(path) -> bool:
        return isinstance(path, (str, Path))

    def np_save(file, arr, *a, **k):
        if not named(file) or not str(file).endswith(".npy"):
            return save(file, arr, *a, **k)
        save(beside(file), arr, *a, **k)
        move(beside(file), file)

    def im_save(self, fp, *a, **k):
        if not named(fp):
            return picture(self, fp, *a, **k)
        picture(self, beside(fp), *a, **k)
        move(beside(fp), fp)

    def write_bytes(self, content):
        n = data(beside(self), content)
        move(beside(self), self)
        return n

    def write_text(self, content, *a, **k):
        n = text(beside(self), content, *a, **k)
        move(beside(self), self)
        return n

    np.save, Image.Image.save, Path.write_bytes, Path.write_text = np_save, im_save, write_bytes, write_text


def _make(job) -> tuple[str, float, str, str]:
    """(map, seconds, what it printed, error). Tried twice: the other process may just have fetched what both wanted."""
    env, args = job
    os.environ.update(env)
    import maps
    start, said = time.time(), io.StringIO()
    for last in (False, True):
        try:
            with contextlib.redirect_stdout(said):
                maps.cached_block(*args)
            return args[0], time.time() - start, said.getvalue(), ""
        except Exception as exc:  # the loop in run.py makes this map again and tells the error
            if last:
                return args[0], time.time() - start, said.getvalue(), f"{type(exc).__name__}: {exc}"[:300]
            time.sleep(2)


def ahead(jobs: list) -> None:
    """jobs: (environment, arguments of maps.cached_block) of every map. The first one is made alone: it fetches the files all maps share."""
    n = min(workers(), len(jobs))
    if n < 2:
        return
    start, busy, made = time.time(), 0.0, 0

    def tell(result) -> None:
        nonlocal busy, made
        name, seconds, said, error = result
        if "taken from the store" in said:
            return
        busy, made = busy + seconds, made + 1
        print(said, end="")
        print(f"  {name}: {seconds:.0f} s" + (f"; to be made again below ({error})" if error else ""), flush=True)

    with ProcessPoolExecutor(n, mp_context=get_context("spawn"), initializer=whole_files) as pool:
        tell(pool.submit(_make, jobs[0]).result())
        for done in as_completed([pool.submit(_make, job) for job in jobs[1:]]):
            tell(done.result())
    print(f"  maps: {made} made, {len(jobs) - made} from the store, {n} at a time: {time.time() - start:.0f} s instead of about {busy:.0f} s", flush=True)
