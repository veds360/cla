# run_collector.py

import json

from dataset_builder import DatasetBuilder


class CollectorRunner:

    def __init__(self):

        self.builder = DatasetBuilder()

    ##########################################################

    def run(
        self,
        repositories,
        output_file="dataset.json",
    ):

        dataset = []

        ######################################################

        for repo in repositories:

            try:

                print(
                    f"Collecting {repo['owner']}/{repo['repo']}..."
                )

                sample = self.builder.build(

                    owner=repo["owner"],

                    repo=repo["repo"],

                    package=repo["package"],

                    label=repo["label"],

                )

                dataset.append(
                    sample
                )

            except Exception as e:

                print(
                    f"Failed: {repo['owner']}/{repo['repo']}"
                )

                print(e)

        ######################################################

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

        ######################################################

        print()

        print(
            f"Saved {len(dataset)} repositories."
        )

        print(
            output_file
        )