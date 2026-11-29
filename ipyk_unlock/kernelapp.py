"""Custom `IPKernelApp` configured to launch `UnlockKernel` and expose the `install` subcommand.

Invoked by the `ipyku-launcher` console script (`python -m ipyku_launcher`).
"""
# - order: 2
# - title: Kernel application

from ipykernel.kernelapp import IPKernelApp
from traitlets import Type

__all__ = ["UnlockKernelApp", "launch_new_instance"]


class UnlockKernelApp(IPKernelApp):
    "`IPKernelApp` subclass defaulting `kernel_class` to `UnlockKernel` with an `install` subcommand."
    kernel_class = Type("ipyk_unlock.unlock_kernel.UnlockKernel", klass="ipykernel.kernelbase.Kernel",
        help="Kernel subclass used by this launcher.").tag(config=True)
    subcommands = {"install": ("ipyk_unlock.kernelspec.InstallUnlockKernelSpecApp", "Install the Unlock kernel")}


launch_new_instance = UnlockKernelApp.launch_instance
