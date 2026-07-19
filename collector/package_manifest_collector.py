# import base64
# import json


# class PackageManifestCollector:

#     def __init__(self):

#         pass

#     ##########################################################

#     @staticmethod
#     def _decode(contents):

#         if contents is None:

#             return ""

#         if contents.get("encoding") != "base64":

#             return ""

#         return base64.b64decode(
#             contents["content"]
#         ).decode(
#             "utf-8",
#             errors="ignore",
#         )

#     ##########################################################

#     def collect(
#         self,
#         context,
#     ):

#         tree = context.get_tree()

#         client = context.client

#         ######################################################
#         # Defaults
#         ######################################################

#         has_security_md = False

#         has_dependabot = False

#         has_renovate = False

#         has_preinstall = False

#         has_install = False

#         has_postinstall = False

#         has_prepare = False

#         ######################################################
#         # Scan repository tree
#         ######################################################

#         for item in tree.get(
#             "tree",
#             [],
#         ):

#             path = item.get(
#                 "path",
#                 "",
#             )

#             lower = path.lower()

#             ##################################################

#             if lower == "security.md":

#                 has_security_md = True

#             ##################################################

#             elif lower == ".github/security.md":

#                 has_security_md = True

#             ##################################################

#             elif lower == ".github/dependabot.yml":

#                 has_dependabot = True

#             ##################################################

#             elif lower == ".github/dependabot.yaml":

#                 has_dependabot = True

#             ##################################################

#             elif lower == "renovate.json":

#                 has_renovate = True

#             ##################################################

#             elif lower == "renovate.json5":

#                 has_renovate = True

#             ##################################################

#             elif lower == ".github/renovate.json":

#                 has_renovate = True

#             ##################################################

#             elif lower.endswith(
#                 "package.json"
#             ):

#                 try:

#                     contents = client.get_contents(

#                         context.owner,

#                         context.repo,

#                         path,

#                     )

#                     text = self._decode(
#                         contents
#                     )

#                     package = json.loads(
#                         text
#                     )

#                     scripts = package.get(
#                         "scripts",
#                         {},
#                     )

#                     has_preinstall = (
#                         "preinstall"
#                         in scripts
#                     )

#                     has_install = (
#                         "install"
#                         in scripts
#                     )

#                     has_postinstall = (
#                         "postinstall"
#                         in scripts
#                     )

#                     has_prepare = (
#                         "prepare"
#                         in scripts
#                     )

#                 except Exception:

#                     pass

#         ######################################################
#         return {

#     "security_governance": {

#         "has_security_md":
#             has_security_md,

#         "has_dependabot":
#             has_dependabot,

#         "has_renovate":
#             has_renovate,

#         "has_dependabot_or_renovate":
#             (
#                 has_dependabot
#                 or
#                 has_renovate
#             ),

#     },


#     "install_script": {

#         "package_json_has_preinstall":
#             has_preinstall,

#         "package_json_has_install":
#             has_install,

#         "package_json_has_postinstall":
#             has_postinstall,

#         "package_json_has_prepare":
#             has_prepare,

#     }

# }

       





import base64
import json


class PackageManifestCollector:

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

    @staticmethod
    def _load_json(
        client,
        context,
        path,
    ):

        try:

            contents = client.get_contents(

                context.owner,

                context.repo,

                path,

            )

            text = PackageManifestCollector._decode(
                contents
            )

            return json.loads(
                text
            )

        except Exception:

            return {}

    ##########################################################

    def collect(
        self,
        context,
    ):

        tree = context.get_tree()

        client = context.client

        ######################################################
        # Security governance
        ######################################################

        has_security_md = False

        has_dependabot = False

        has_renovate = False

        ######################################################
        # Generic execution signals
        ######################################################

        has_install_execution = False

        has_build_execution = False

        has_lifecycle_script = False

        ######################################################
        # Scan repository tree
        ######################################################

        for item in tree.get(
            "tree",
            [],
        ):

            path = item.get(
                "path",
                "",
            )

            lower = path.lower()

            ##################################################
            # Security policy
            ##################################################

            if lower in (
                "security.md",
                ".github/security.md",
            ):

                has_security_md = True

            ##################################################
            # Dependabot
            ##################################################

            elif lower in (
                ".github/dependabot.yml",
                ".github/dependabot.yaml",
            ):

                has_dependabot = True

            ##################################################
            # Renovate
            ##################################################

            elif lower in (
                "renovate.json",
                "renovate.json5",
                ".github/renovate.json",
                ".github/renovate.json5",
            ):

                has_renovate = True

            ##################################################
            # npm / JavaScript
            ##################################################

            elif lower.endswith(
                "package.json"
            ):

                package = self._load_json(

                    client,

                    context,

                    path,

                )

                scripts = package.get(
                    "scripts",
                    {},
                )

                if not isinstance(
                    scripts,
                    dict,
                ):

                    scripts = {}

                ##################################################
                # Lifecycle scripts
                ##################################################

                lifecycle_scripts = {

                    "preinstall",
                    "install",
                    "postinstall",
                    "prepare",

                }

                if any(

                    script in scripts

                    for script in lifecycle_scripts

                ):

                    has_lifecycle_script = True

                ##################################################
                # Install execution
                ##################################################

                if any(

                    script in scripts

                    for script in (

                        "preinstall",
                        "install",
                        "postinstall",

                    )

                ):

                    has_install_execution = True

                ##################################################
                # Build execution
                ##################################################

                if "prepare" in scripts:

                    has_build_execution = True

            ##################################################
            # Python build/install configuration
            ##################################################

            elif lower in (
                "setup.py",
                "setup.cfg",
                "pyproject.toml",
            ):

                has_build_execution = True

            ##################################################
            # Rust build script
            ##################################################

            elif lower.endswith(
                "/build.rs"
            ) or lower == "build.rs":

                has_build_execution = True

            ##################################################
            # Ruby build/install related files
            ##################################################

            elif lower.endswith(
                ".gemspec"
            ):

                has_build_execution = True

            ##################################################
            # Generic build files
            ##################################################

            elif lower in (
                "makefile",
                "cmakelists.txt",
                "build.gradle",
                "build.gradle.kts",
                "pom.xml",
            ):

                has_build_execution = True

            ##################################################
            # Composer
            ##################################################

            elif lower.endswith(
                "composer.json"
            ):

                composer = self._load_json(

                    client,

                    context,

                    path,

                )

                scripts = composer.get(
                    "scripts",
                    {},
                )

                if isinstance(
                    scripts,
                    dict,
                ) and len(scripts) > 0:

                    has_lifecycle_script = True

                    has_install_execution = True

        ######################################################
        # Return normalized features
        ######################################################

        return {

            "security_governance": {

                "has_security_md":
                    has_security_md,

                "has_dependabot":
                    has_dependabot,

                "has_renovate":
                    has_renovate,

                "has_dependabot_or_renovate":
                    (
                        has_dependabot
                        or
                        has_renovate
                    ),

            },

            "install_script": {

                "has_install_execution":
                    has_install_execution,

                "has_build_execution":
                    has_build_execution,

                "has_lifecycle_script":
                    has_lifecycle_script,

            },

        }