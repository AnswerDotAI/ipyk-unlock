"""Install the `python3-unlock` Jupyter kernelspec pointing at `ipyku_launcher`.

Run `ipyku-launcher install --user` (or `--sys-prefix`) from the command line, or call `install()` directly from Python.
"""
# - order: 3
# - title: Kernelspec installation

import errno, platform, shutil, sys

from ipykernel import kernelspec as ipks
from jupyter_client.kernelspec import KernelSpecManager
from traitlets import Unicode

__all__ = ["install", "InstallUnlockKernelSpecApp"]

KERNEL_NAME = f"{ipks.KERNEL_NAME}-unlock"
DISPLAY_NAME = f"Python {sys.version_info[0]} (unlock)"


def install(
    kernel_spec_manager: KernelSpecManager | None = None, # `KernelSpecManager` instance (created when omitted)
    user: bool = False,                                   # Install into the user's Jupyter data directory?
    kernel_name: str = KERNEL_NAME,                       # Kernelspec directory name (defaults to `python3-unlock`)
    display_name: str | None = None,                      # Display name shown in Jupyter clients
    prefix: str | None = None,                            # Environment prefix to install under (e.g. `sys.prefix`)
    profile: str | None = None,                           # Optional IPython profile name passed via `--profile`
    env: dict[str, str] | None = None,                    # Extra environment variables written into `kernel.json`
    frozen_modules: bool = False,                         # Keep CPython frozen modules enabled instead of `-Xfrozen_modules=off`?
) -> str:                                                 # Destination path of the installed kernelspec directory
    "Write and install the `ipyku_launcher` Jupyter kernelspec, returning its installed path."
    if kernel_spec_manager is None: kernel_spec_manager = KernelSpecManager()
    if env is None: env = {}
    if kernel_name != KERNEL_NAME and display_name is None: display_name = kernel_name

    overrides = dict(display_name=display_name or DISPLAY_NAME, argv=ipks.make_ipkernel_cmd(mod="ipyku_launcher"))
    extra_arguments = ["--profile", profile] if profile else None

    if extra_arguments:
        overrides["argv"] = ipks.make_ipkernel_cmd(mod="ipyku_launcher", extra_arguments=extra_arguments)
        if display_name is None: overrides["display_name"] = "Python %i [profile=%s] (unlock)" % (sys.version_info[0], profile)

    if platform.python_implementation() == "CPython":
        if not frozen_modules:
            overrides["argv"] = ipks.make_ipkernel_cmd(mod="ipyku_launcher", extra_arguments=extra_arguments,
                python_arguments=["-Xfrozen_modules=off"])
        elif "PYDEVD_DISABLE_FILE_VALIDATION" not in env: env["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"

    if env: overrides["env"] = env
    path = ipks.write_kernel_spec(overrides=overrides)
    dest = kernel_spec_manager.install_kernel_spec(path, kernel_name=kernel_name, user=user, prefix=prefix)
    shutil.rmtree(path)
    return dest


class InstallUnlockKernelSpecApp(ipks.InstallIPythonKernelSpecApp):
    "CLI subcommand (`ipyku-launcher install`) that parses flags and delegates to `install`."
    name = Unicode("ipyku-kernel-install")

    def start(self) -> None:
        "Parse CLI arguments and install the Unlock kernelspec."
        import argparse
        parser = argparse.ArgumentParser(prog=self.name, description="Install the Unlock kernel spec.")
        parser.add_argument("--user", action="store_true", help="Install for the current user instead of system-wide")
        parser.add_argument("--name", type=str, default=KERNEL_NAME,
            help="Specify a name for the kernelspec. This is needed to have multiple kernels.")
        parser.add_argument("--display-name", type=str, help="Specify the display name for the kernelspec.")
        parser.add_argument("--profile", type=str, help="Specify an IPython profile to load.")
        parser.add_argument("--prefix", type=str, help="Specify an install prefix for the kernelspec.")
        parser.add_argument("--sys-prefix", action="store_const", const=sys.prefix, dest="prefix",
            help="Install to Python's sys.prefix.")
        parser.add_argument("--env", action="append", nargs=2, metavar=("ENV", "VALUE"),
            help="Set environment variables for the kernel.")
        parser.add_argument("--frozen-modules", action="store_true", help="Enable frozen modules for faster startup.")
        opts = parser.parse_args(self.argv)
        if opts.env: opts.env = dict(opts.env)
        try:
            dest = install(user=opts.user, kernel_name=opts.name, profile=opts.profile, prefix=opts.prefix,
                display_name=opts.display_name, env=opts.env, frozen_modules=opts.frozen_modules)
        except OSError as e:
            if e.errno == errno.EACCES:
                print(e, file=sys.stderr)
                if opts.user: print("Perhaps you want `sudo` or `--user`?", file=sys.stderr)
                self.exit(1)
            raise
        print(f"Installed kernelspec {opts.name} in {dest}")
