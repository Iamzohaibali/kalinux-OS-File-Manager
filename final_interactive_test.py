#!/usr/bin/env python3
"""Interactive feature test runner for Kali File Manager."""

import builtins
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, List

from colorama import Fore, Style, init

from src.core.file_manager import FileManager
from src.features.metadata_viewer import MetadataViewer
from src.features.permissions_manager import PermissionsManager
from src.operations.compression_operations import CompressionOperations
from src.operations.directory_operations import DirectoryOperations
from src.operations.file_operations import FileOperations
from src.operations.search_operations import SearchOperations
from src.operations.security_operations import SecurityOperations
from src.utils.display import DisplayManager

init(autoreset=True)


class InteractiveTestRunner:
    """Guide users through interactive checks of major features."""

    def __init__(self) -> None:
        self.display = DisplayManager()
        self.base_dir = Path(tempfile.mkdtemp(prefix="kfm_feature_test_"))
        self.current_path = str(self.base_dir)
        self.file_ops = FileOperations(self.display)
        self.dir_ops = DirectoryOperations(self.display)
        self.search_ops = SearchOperations(self.display)
        self.security_ops = SecurityOperations(self.display)
        self.compression_ops = CompressionOperations(self.display)
        self.metadata_viewer = MetadataViewer(self.display)
        self.permissions_manager = PermissionsManager(self.display)

        # Use the real FileManager for undo validation without launching its loop
        self.fm = FileManager(self.display)
        self.fm.current_path = self.current_path

    @contextmanager
    def mocked_input(self, answers: Iterable[str]):
        """Temporarily override input() with canned answers."""
        original_input = builtins.input
        iterator = iter(answers)

        def _fake_input(prompt: str = "") -> str:
            print(prompt, end="")
            try:
                return next(iterator)
            except StopIteration:
                return ""

        builtins.input = _fake_input
        try:
            yield
        finally:
            builtins.input = original_input

    def run(self) -> None:
        print(f"\n{Fore.CYAN}╔══════════════════════════════════════════╗")
        print(f"║{Fore.YELLOW}   KALI FILE MANAGER - FEATURE TEST   {Fore.CYAN}║")
        print(f"╚══════════════════════════════════════════╝{Style.RESET_ALL}\n")
        print(f"Working in temporary sandbox: {self.base_dir}\n")

        menu = {
            "1": ("Basic file operations + undo", self.basic_file_flow),
            "2": ("Directory and compression checks", self.directory_flow),
            "3": ("Security (hash + shred)", self.security_flow),
            "4": ("Search, metadata, permissions", self.search_and_metadata_flow),
            "a": ("Run every test", self.run_all),
            "q": ("Quit and clean up", None),
        }

        while True:
            print(f"{Fore.YELLOW}Choose a test to run:{Style.RESET_ALL}")
            for key, (label, _) in menu.items():
                print(f"  {key}) {label}")
            choice = input(f"\n{Fore.CYAN}[test]$ {Style.RESET_ALL}").strip().lower()

            if choice == "q":
                break
            if choice in menu and menu[choice][1]:
                menu[choice][1]()
            else:
                print(f"{Fore.RED}Invalid choice. Try again.{Style.RESET_ALL}\n")

        self.cleanup()

    def basic_file_flow(self) -> None:
        print(f"\n{Fore.CYAN}▶ Basic file operations with undo{Style.RESET_ALL}")
        sample = self.base_dir / "sample.txt"

        # Create and populate file
        created = self.file_ops.create_file(self.current_path, sample.name)
        if created:
            sample.write_text("Initial content for undo test.\n")
            print(f"{Fore.GREEN}Wrote sample content.{Style.RESET_ALL}")

        # Rename
        renamed = self.file_ops.rename_item(self.current_path, sample.name, "renamed.txt")
        if not renamed:
            return
        renamed_path = self.base_dir / "renamed.txt"

        # Copy
        copied, dest_path = self.file_ops.copy_item(self.current_path, renamed_path.name, "copy.txt")
        if copied:
            print(f"{Fore.GREEN}Copied file to copy.txt{Style.RESET_ALL}")

        # Move
        moved, moved_path = self.file_ops.move_item(self.current_path, "copy.txt", "moved.txt")
        if moved:
            print(f"{Fore.GREEN}Moved copy to moved.txt{Style.RESET_ALL}")

        # Delete via FileManager to exercise undo
        with self.mocked_input(["y", ""]):
            self.fm.delete_file([renamed_path.name])
        with self.mocked_input([""]):
            self.fm.undo_last()

        print(f"{Fore.GREEN}Basic flow completed. Files present: {[p.name for p in self.base_dir.iterdir()]}{Style.RESET_ALL}\n")

    def directory_flow(self) -> None:
        print(f"\n{Fore.CYAN}▶ Directory operations and compression{Style.RESET_ALL}")
        folder = self.base_dir / "demo_dir"
        created = self.dir_ops.create_directory(self.current_path, folder.name)
        if not created:
            return

        # Populate demo directory
        for idx in range(3):
            file_path = folder / f"file_{idx}.txt"
            file_path.write_text(f"Payload {idx}\n")

        # Zip and unzip
        self.compression_ops.zip_folder(self.current_path, folder.name)
        zip_name = f"{folder.name}.zip"
        self.compression_ops.extract_zip(self.current_path, zip_name)

        # Delete directory via FileManager for undo support
        with self.mocked_input(["y", ""]):
            self.fm.delete_directory([folder.name])
        with self.mocked_input([""]):
            self.fm.undo_last()

        print(f"{Fore.GREEN}Directory flow finished. Contents: {[p.name for p in self.base_dir.iterdir()]}{Style.RESET_ALL}\n")

    def security_flow(self) -> None:
        print(f"\n{Fore.CYAN}▶ Security: hash and shred{Style.RESET_ALL}")
        target = self.base_dir / "secret.bin"
        target.write_bytes(os.urandom(2048))

        self.security_ops.generate_hashes(self.current_path, target.name)
        with self.mocked_input(["DELETE"]):
            self.security_ops.secure_delete(self.current_path, target.name, passes=2)
        print(f"{Fore.GREEN}Secure delete invoked. Exists now? {target.exists()}{Style.RESET_ALL}\n")

    def search_and_metadata_flow(self) -> None:
        print(f"\n{Fore.CYAN}▶ Search, metadata, and permissions{Style.RESET_ALL}")
        meta_target = self.base_dir / "info.txt"
        meta_target.write_text("Metadata check file\n")

        self.search_ops.search_by_name(self.current_path, "info")
        self.metadata_viewer.show_metadata(self.current_path, meta_target.name)
        self.permissions_manager.view_permissions(self.current_path, meta_target.name)
        print(f"{Fore.GREEN}Search and metadata checks done.{Style.RESET_ALL}\n")

    def run_all(self) -> None:
        self.basic_file_flow()
        self.directory_flow()
        self.security_flow()
        self.search_and_metadata_flow()

    def cleanup(self) -> None:
        print(f"\n{Fore.YELLOW}Cleaning up sandbox at {self.base_dir}{Style.RESET_ALL}")
        shutil.rmtree(self.base_dir, ignore_errors=True)
        print(f"{Fore.GREEN}Done.\n{Style.RESET_ALL}")


def main() -> None:
    runner = InteractiveTestRunner()
    runner.run()


if __name__ == "__main__":
    main()
