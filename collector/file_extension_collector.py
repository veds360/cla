import os


class FileExtensionCollector:

    def __init__(self):

        pass

    ##########################################################

    def collect(
        self,
        context,
    ):

        tree = context.get_tree()

        extensions = set()

        ######################################################

        for item in tree.get(
            "tree",
            [],
        ):

            ##################################################

            if item.get("type") != "blob":

                continue

            ##################################################

            path = item.get(
                "path",
                "",
            )

            ##################################################

            _, ext = os.path.splitext(
                path
            )

            if not ext:

                continue

            ##################################################

            ext = ext.lower()

            extensions.add(
                ext
            )

        ######################################################

        return sorted(
            extensions
        )