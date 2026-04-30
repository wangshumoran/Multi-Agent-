class CodeAnalyzer:
    def analyze_structure(self, files: list[dict]) -> dict:
        analysis = {
            "total_files": len(files),
            "total_lines": 0,
            "total_chars": 0,
            "languages": {},
            "dependencies": [],
        }
        for f in files:
            lines = f["content"].split("\n")
            analysis["total_lines"] += len(lines)
            analysis["total_chars"] += len(f["content"])
            ext = f["path"].split(".")[-1] if "." in f["path"] else "unknown"
            analysis["languages"][ext] = analysis["languages"].get(ext, 0) + 1

        return analysis

    def find_entry_points(self, files: list[dict]) -> list[str]:
        entry_patterns = [
            "main.py", "app.py", "index.js", "main.go",
            "main.rs", "Program.cs", "App.tsx", "main.ts",
        ]
        entries = []
        for f in files:
            basename = f["path"].split("/")[-1].split("\\")[-1]
            if basename in entry_patterns:
                entries.append(f["path"])
        return entries

    def summarize_file(self, file_info: dict) -> str:
        lines = file_info["content"].split("\n")
        return (
            f"File: {file_info['path']} | "
            f"Lines: {len(lines)} | "
            f"Chars: {len(file_info['content'])}"
        )


code_analyzer = CodeAnalyzer()
