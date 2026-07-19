import json

from dataset_builder import DatasetBuilder
from validator import SampleValidator


REPOSITORIES = [
    {
        "owner": "pallets",
        "repo": "flask",
        "package": "flask",
        "label": 0,
    },
    {
        "owner": "pallets",
        "repo": "werkzeug",
        "package": "werkzeug",
        "label": 0,
    },
    {
        "owner": "pallets",
        "repo": "jinja",
        "package": "jinja2",
        "label": 0,
    },
    {
        "owner": "pallets",
        "repo": "click",
        "package": "click",
        "label": 0,
    },

    {
        "owner": "numpy",
        "repo": "numpy",
        "package": "numpy",
        "label": 0,
    },
    {
        "owner": "scipy",
        "repo": "scipy",
        "package": "scipy",
        "label": 0,
    },

    {
        "owner": "pytorch",
        "repo": "pytorch",
        "package": "torch",
        "label": 0,
    },
    {
        "owner": "huggingface",
        "repo": "transformers",
        "package": "transformers",
        "label": 0,
    },
]


def main():

    builder = DatasetBuilder()

    validator = SampleValidator()

    dataset = []

    ##################################################
    # Collect repositories
    ##################################################

    for repo_info in REPOSITORIES:

        repo_id = (
            f"{repo_info['owner']}/"
            f"{repo_info['repo']}"
        )

        print(
            "\n" + "=" * 70
        )

        print(
            f"COLLECTING: {repo_id}"
        )

        print(
            "=" * 70
        )

        try:

            result = builder.build(

                owner=repo_info["owner"],

                repo=repo_info["repo"],

                package=repo_info["package"],

                label=repo_info["label"],

            )

        except Exception as e:

            print(
                f"[FAILED] Collection failed for {repo_id}"
            )

            print(
                "Reason:",
                e,
            )

            continue

        ##################################################
        # Validate
        ##################################################

        validation = validator.validate(
            result
        )

        if not validation["valid"]:

            print(
                f"[INVALID] {repo_id}"
            )

            for error in validation["errors"]:

                print(
                    f"  - {error}"
                )

            continue

        print(
            f"[VALID] {repo_id}"
        )

        dataset.append(
            result
        )

    ##################################################
    # Save dataset
    ##################################################

    output_file = "test_dataset.json"

    with open(
        output_file,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            dataset,
            f,
            indent=4,
        )

    ##################################################
    # Summary
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "COLLECTION SUMMARY"
    )

    print(
        "=" * 70
    )

    print(
        f"Requested: {len(REPOSITORIES)}"
    )

    print(
        f"Valid:     {len(dataset)}"
    )

    print(
        f"Invalid:   "
        f"{len(REPOSITORIES) - len(dataset)}"
    )

    print(
        f"\nSaved to: {output_file}"
    )


if __name__ == "__main__":

    main()