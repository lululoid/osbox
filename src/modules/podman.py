from pathlib import Path
import subprocess
import logging

logger = logging.getLogger(Path(__file__).stem)
logging.basicConfig(level=logging.INFO)


class PodmanBridge:
    def __init__(self, tag: str, prefix: list[str] | None = None) -> None:
        if prefix is None:
            prefix = []
        self.prefix = prefix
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
        args = (
            self.prefix
            + ["podman", "run"]
            + self.run_args
            + list(extra_args)
            + [self.tag]
        )
        subprocess.run(args, check=check, stdout=stdout)

    def start(
        self, *extra_args: str, check: bool = True, stdout: int | None = None
    ) -> None:
        args = self.prefix + ["podman", "start"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check, stdout=stdout)
        print(f"- Container {self.tag} started.")

    def enter(
        self,
        shell: str = "/bin/bash",
        extra_args: list[str] | None = None,
        check: bool = True,
        stdout: int | None = None,
    ) -> None:
        extra_args = extra_args or []
        args = self.prefix + ["podman", "exec", "-it"] + extra_args + [self.tag, shell]
        subprocess.run(args, check=check, stdout=stdout)

    def stop(
        self, *extra_args: str, check: bool = True, stdout: int | None = None
    ) -> None:
        args = self.prefix + ["podman", "stop"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check, stdout=stdout)

    def rm(self, *extra_args: str, check: bool = True) -> None:
        args = self.prefix + ["podman", "rm"] + list(extra_args) + [self.tag]
        subprocess.run(args, check=check)

    def exec(
        self, *commands: str, extra_args: list[str] | None = None, check: bool = True
    ) -> None:
        extra_args = extra_args or []
        args = (
            self.prefix + ["podman", "exec"] + extra_args + [self.tag] + list(commands)
        )
        subprocess.run(args, check=check)

    def cp(
        self,
        src: str,
        dest: str | Path,
        extra_args: list[str] | None = None,
        check: bool = True,
    ) -> None:
        extra_args = extra_args or []
        args = self.prefix + ["podman", "cp"] + extra_args + [src, dest]
        subprocess.run(args, check=check)

    def commit(
        self,
        *extra_args: str,
        target: str | None = None,
        check: bool = True,
        stdout: int | None = None,
    ) -> None:
        if target is None:
            target = self.tag
        args = (
            self.prefix
            + ["podman", "commit"]
            + list(extra_args)
            + [self.tag]
            + [target]
        )
        subprocess.run(args, check=check, stdout=stdout)

    def is_cont_exists(self):
        return (
            subprocess.run(
                ["podman", "container", "exists", self.tag],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )

    def is_cont_alive(self):
        stdout = subprocess.run(
            ["podman", "inspect", "--format", "{{.State.Running}}", self.tag],
            capture_output=True,
            check=False,
            text=True,
        ).stdout.strip("\n'")
        logger.debug(f"Container state for {self.tag}: {stdout}")
        return stdout == "true"

    def is_img_exist(self):
        return (
            subprocess.run(
                ["podman", "image", "exists", self.tag],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )
