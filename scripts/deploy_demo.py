"""Publish only the static sample bundle to the owner's Space."""
from pathlib import Path
from huggingface_hub import HfApi

if __name__ == "__main__":
    api = HfApi()
    repo = api.whoami()["name"] + "/interview-pilot-ai"
    api.create_repo(repo, repo_type="space", space_sdk="static", private=False, exist_ok=True)
    commit = api.upload_folder(repo_id=repo, repo_type="space",
        folder_path=Path(__file__).resolve().parents[1] / "demo",
        allow_patterns=["README.md","index.html","cases.js","demo.js","report.js"],
        commit_message="Publish interactive interview practice with fictional sample data")
    print(commit.commit_url)
