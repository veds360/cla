# parallel_runner.py

import json
from validator import SampleValidator

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed,
)

from dataset_builder import DatasetBuilder

from checkpoint_manager import CheckpointManager
class ParallelCollectorRunner:

    def __init__(
        self,
        max_workers=5,
        checkpoint_file="checkpoint.json",
    ):

        self.max_workers = max_workers
        self.checkpoint = CheckpointManager(
        checkpoint_file
        )
        self.validator = SampleValidator()

        ##################################################
        # Each worker will create its own builder
        ##################################################

    ##########################################################
    def get_repo_id(self, repo):

        return f"{repo['owner']}/{repo['repo']}"
    


    def _collect_one(
        self,
        repo_info,
    ):

        try:

            builder = DatasetBuilder()

            print(
                f"[START] {repo_info['owner']}/{repo_info['repo']}"
            )

            result = builder.build(

                owner=repo_info["owner"],

                repo=repo_info["repo"],

                package=repo_info["package"],

                label=repo_info["label"],

            )

            print(
                f"[DONE] {repo_info['owner']}/{repo_info['repo']}"
            )

            return result


        except Exception as e:

            print(
                f"[FAILED] {repo_info['owner']}/{repo_info['repo']}"
            )

            print(
                "Reason:",
                e,
            )

            return None

    ##########################################################

    def run(
        self,
        repositories,
        output_file="dataset.json",
    ):

        #dataset = []
        dataset = self.checkpoint.get_all()
        remaining = []

        for repo in repositories:

            repo_id = (
                f"{repo['owner']}/{repo['repo']}"
            )

            if self.checkpoint.exists(
                repo_id
            ):

                print(
                    f"[SKIP] {repo_id}"
                )

                continue

            remaining.append(repo)

        ##################################################
        # Thread pool
        ##################################################

        with ThreadPoolExecutor(
            max_workers=self.max_workers
        ) as executor:


            futures = [

                executor.submit(
                    self._collect_one,
                    repo,
                )

                for repo in remaining

            ]


            ##################################################
            # Collect results
            ##################################################

            for future in as_completed(futures):

                result = future.result()

                # if result is not None:

                #     dataset.append(
                #         result
                #     )
                if result is not None:
                    # repo_id = (
                    #     result.get("full_name")
                    #     or
                    #     f"{result['owner']}/{result['repo']}"
                    # )
                    # self.checkpoint.add(
                    #     repo_id,
                    #     result,
                    # )

                    # dataset.append(
                    #     result
                    # )
                    validation = self.validator.validate(
                        result
                    )

                    if not validation["valid"]:

                        repo_id = (
                            result.get("full_name")
                            or
                            f"{result['owner']}/{result['repo']}"
                        )

                        print(
                            f"[INVALID] {repo_id}"
                        )

                        for error in validation["errors"]:

                            print(
                                f"  - {error}"
                            )

                        continue

                    ##################################################
                    # Valid sample
                    ##################################################

                    repo_id = (
                        result.get("full_name")
                        or
                        f"{result['owner']}/{result['repo']}"
                    )

                    self.checkpoint.add(
                        repo_id,
                        result,
                    )

                    dataset.append(
                        result
                    )

                    print(
                        f"[VALID] {repo_id}"
                    )


        ##################################################
        # Save dataset
        ##################################################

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


        print(
            "\nFinished."
        )

        print(
            f"Collected {len(dataset)} repositories."
        )

        print(
            f"Saved to {output_file}"
        )