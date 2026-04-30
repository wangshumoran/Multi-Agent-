import os
import glob as glob_mod
from typing import Optional


class FileTools:
    FILE_EXTENSIONS = {
        ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs",
        ".java", ".kt", ".c", ".cpp", ".h", ".hpp", ".cs",
        ".rb", ".php", ".swift", ".scala", ".vue", ".svelte",
        ".html", ".css", ".scss", ".json", ".yaml", ".yml",
        ".toml", ".md", ".txt", ".sql", ".sh", ".bat", ".ps1",
        ".xml", ".dockerfile", ".env", ".gitignore", ".cfg",
        ".ini", ".conf", ".proto", ".graphql", ".prisma",
    }

    def load_files(
        self,
        directory: str,
        max_files: int = 150,
        max_size_per_file: int = 200_000,
        max_total_chars: int = 2_000_000,
    ) -> list[dict]:
        results = []
        total_chars = 0
        for root, dirs, files in os.walk(directory):
            dirs[:] = [
                d for d in dirs
                if not d.startswith(".")
                and d not in ("node_modules", "__pycache__", ".git",
                               "venv", ".venv", "dist", "build", ".next",
                               "target", "bin", "obj")
            ]
            for filename in sorted(files):
                if len(results) >= max_files:
                    break
                ext = os.path.splitext(filename)[1].lower()
                if ext not in self.FILE_EXTENSIONS:
                    continue

                filepath = os.path.join(root, filename)
                if os.path.getsize(filepath) > max_size_per_file * 2:
                    continue

                try:
                    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                        content = f.read(max_size_per_file)
                except Exception:
                    continue

                rel_path = os.path.relpath(filepath, directory)
                results.append({"path": rel_path, "content": content})
                total_chars += len(content)
                if total_chars > max_total_chars:
                    break

            if total_chars > max_total_chars:
                break

        return results

    def save_file(self, path: str, content: str):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    def list_project_files(self, directory: str, pattern: str = "**/*") -> list[str]:
        files = glob_mod.glob(pattern, root_dir=directory, recursive=True)
        ignore_dirs = {"node_modules", "__pycache__", ".git", "venv",
                        ".venv", "dist", "build", ".next", "target"}
        return [
            f for f in files
            if not any(ig in f.split(os.sep) for ig in ignore_dirs)
        ]


file_tools = FileTools()
