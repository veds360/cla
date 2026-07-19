import json

with open(
    "collector/test_dataset.json",
    "r",
    encoding="utf-8"
) as f:
    dataset = json.load(f)

for repo in dataset:

    print("\nREPO:", repo["full_name"])

    print(
        "Number of file extensions:",
        len(repo.get("file_extensions", []))
    )

    print(
        "First 30:",
        repo.get("file_extensions", [])[:30]
    )