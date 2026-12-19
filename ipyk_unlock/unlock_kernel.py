"""Custom `IPythonKernel` subclass with an unlocked main asyncio execution loop.

Replaces `IPythonKernel._main_asyncio_lock` with `contextlib.nullcontext()` so concurrent asyncio coroutines and out-of-band shell messages are not serialized behind the main kernel lock.
"""
# - order: 1
# - title: Unlocked kernel

import contextlib
from importlib.metadata import version
from ipykernel.ipkernel import IPythonKernel

__all__ = ["UnlockKernel"]


class UnlockKernel(IPythonKernel):
    "IPython kernel subclass whose `_main_asyncio_lock` is a no-op `contextlib.nullcontext()`."
    implementation = "unlock-kernel"
    implementation_version = version("ipyk-unlock")
    language = "python"
    language_version = "3.x"
    language_info = dict(name="python", mimetype="text/x-python", file_extension=".py", nbconvert_exporter="python")
    banner = "Unlock kernel"

    def __init__(self, *args, **kwargs):
        "Initialize `IPythonKernel` and replace `_main_asyncio_lock` with `contextlib.nullcontext()`."
        super().__init__(*args, **kwargs)
        self._main_asyncio_lock = contextlib.nullcontext()
