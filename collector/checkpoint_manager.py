# checkpoint_manager.py

import json
import os


class CheckpointManager:

    def __init__(
        self,
        path="checkpoint.json",
    ):

        self.path = path

        self.completed = {}

        self.load()

    ##########################################################

    def load(self):

        if not os.path.exists(
            self.path
        ):

            self.completed = {}

            return


        with open(
            self.path,
            "r",
            encoding="utf-8",
        ) as f:

            self.completed = json.load(f)


    ##########################################################

    def exists(
        self,
        repo_id,
    ):

        return repo_id in self.completed


    ##########################################################

    def add(
        self,
        repo_id,
        result,
    ):

        self.completed[repo_id] = result

        self.save()


    ##########################################################

    def save(self):

        with open(
            self.path,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                self.completed,
                f,
                indent=4,
            )


    ##########################################################

    def get_all(self):

        return list(
            self.completed.values()
        )