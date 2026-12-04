import subprocess


class PodmanBridge:
    def __init__(self, tag: str) -> None:
        self.tag = tag
        self.run_args: list[str] = []

    def run_default(self) -> None:
        self.run_args += [
            "-d",
            "--userns=keep-id",
            "--name",
            self.tag,
            "--security-opt",
            "label=type:container_runtime_t",
        ]

    def add_args(self, *args: str) -> None:
        self.run_args += list(args)

    def run(
        self, *extra_args: str, check: bool = True, stdout: int | None = None
    ) -> None:
        args = ["podman", "run"] + self.run_args + list(extra_args) + [self.tag]
        subprocess.run(args, check=check, stdout=stdout)

    def start(
        self, *extra_args: str, check: bool = True, stdout: int | None = None
    ) -> None:
        args = ["podman", "start"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check, stdout=stdout)

    def enter(
        self,
        shell: str = "/bin/bash",
        extra_args: list[str] | None = None,
        check: bool = True,
        stdout: int | None = None,
    ) -> None:
        extra_args = extra_args or []
        args = ["podman", "exec", "-it"] + extra_args + [self.tag, shell]
        subprocess.run(args, check=check, stdout=stdout)

    def stop(
        self, *extra_args: str, check: bool = True, stdout: int | None = None
    ) -> None:
        args = ["podman", "stop"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check, stdout=stdout)

    def rm(self, *extra_args: str, check: bool = True) -> None:
        args = ["podman", "rm"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check)

    def exec(
        self, *commands: str, extra_args: list[str] | None = None, check: bool = True
    ) -> None:
        extra_args = extra_args or []
        args = ["podman", "exec"] + extra_args + [self.tag] + list(commands)
        subprocess.run(args, check=check)

    def cp(
        self,
        src: str,
        dest: str,
        extra_args: list[str] | None = None,
        check: bool = True,
    ) -> None:
        extra_args = extra_args or []
        args = ["podman", "cp"] + extra_args + [src, dest]
        subprocess.run(args, check=check)
