import base64
import re

class WorkflowCollector:

    def __init__(self):

        pass

    ##########################################################

    @staticmethod
    def _decode(contents):

        if contents is None:

            return ""

        if contents.get("encoding") != "base64":

            return ""

        return base64.b64decode(

            contents["content"]

        ).decode(

            "utf-8",

            errors="ignore",

        )

    ##########################################################

    def collect(
        self,
        context,
    ):

        tree = context.get_tree()

        client = context.client

        ######################################################

        workflow_files = []

        ######################################################

        for item in tree.get(
            "tree",
            [],
        ):

            path = item.get(
                "path",
                "",
            )

            if (
                path.startswith(
                    ".github/workflows/"
                )
                and path.endswith(
                    (
                        ".yml",
                        ".yaml",
                    )
                )
            ):

                workflow_files.append(
                    path
                )

        ######################################################

        has_workflows = (
            len(workflow_files) > 0
        )

        workflow_count = len(
            workflow_files
        )

        has_pull_request_target = False

        has_write_all_permissions = False

        has_explicit_permissions = False

        has_secret_reference = False

        total_uses = 0

        sha_pinned = 0

        ######################################################

        for workflow in workflow_files:

            try:

                contents = client.get_contents(

                    context.owner,

                    context.repo,

                    workflow,

                )

            except Exception:

                continue

            text = self._decode(
                contents
            )

            ##################################################

            if "pull_request_target" in text:

                has_pull_request_target = True

            ##################################################

            if "write-all" in text:

                has_write_all_permissions = True

            ##################################################

            if "permissions:" in text:

                has_explicit_permissions = True

            ##################################################

            if "${{ secrets." in text:

                has_secret_reference = True

            ##################################################
            # SHA pinning
            ##################################################

            for line in text.splitlines():

                line = line.strip()

                if not line.startswith(
                    "uses:"
                ):

                    continue

                total_uses += 1

                ref = line.split("@")[-1]

                # if len(ref) == 40:

                #     sha_pinned += 1
                if re.fullmatch(
                    r"[0-9a-fA-F]{40}",
                    ref
                ):
                    sha_pinned += 1

        ######################################################

        if total_uses == 0:

            sha_ratio = 0.0

        else:

            sha_ratio = (

                sha_pinned

                /

                total_uses

            )

        ######################################################

        return {

            "workflow_count":
                workflow_count,

            "has_workflows":
                has_workflows,

            "has_pull_request_target":
                has_pull_request_target,

            "has_write_all_permissions":
                has_write_all_permissions,

            "has_explicit_permissions":
                has_explicit_permissions,

            "has_secret_reference":
                has_secret_reference,

            "sha_pinned_action_ratio":
                sha_ratio,

        }