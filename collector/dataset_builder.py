# dataset_builder.py

from context import CollectorContext
import time

from maintenance_collector import MaintenanceCollector
from release_collector import ReleaseCollector
from contributor_collector import ContributorCollector
from issue_collector import IssueCollector
from pr_collector import PRCollector
from popularity_collector import PopularityCollector
from workflow_collector import WorkflowCollector
from package_manifest_collector import PackageManifestCollector
from file_extension_collector import FileExtensionCollector


class DatasetBuilder:

    def __init__(self):

        self.maintenance = MaintenanceCollector()

        self.releases = ReleaseCollector()

        self.contributors = ContributorCollector()

        self.issues = IssueCollector()

        self.prs = PRCollector()

        self.popularity = PopularityCollector()

        self.workflow = WorkflowCollector()

        self.package_manifest = PackageManifestCollector()

        self.file_extensions = FileExtensionCollector()

    ##########################################################

    def build(
        self,
        owner,
        repo,
        package,
        label,
    ):

        ######################################################
        # Shared context
        ######################################################

        context = CollectorContext(
            owner,
            repo,
        )

        ######################################################
        # Collect metrics
        ######################################################

        # maintenance = (self.maintenance.collect(
        #     context
        # ) or {}
        # )

        # releases = (self.releases.collect(
        #     context
        # )
        # or {}
        # )

        # contributors = (self.contributors.collect(
        #     context
        # )
        # or {}
        # )

        # issues = (self.issues.collect(
        #     context
        # )
        # or {}
        # )

        # prs = (self.prs.collect(
        #     context
        # )
        # or {}
        # )

        # popularity = (self.popularity.collect(
        #     context
        # )
        # or {}
        # )

        # workflow = (self.workflow.collect(
        #     context
        # )
        # or {}
        # )

        # package_manifest = (self.package_manifest.collect(
        #     context
        # )
        # or {}
        # )

        # file_extensions = (self.file_extensions.collect(
        #     context
        # )
        # or []
        # )
        start = time.perf_counter()

        t = time.perf_counter()
        maintenance = self.maintenance.collect(context) or {}
        print(f"MaintenanceCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        releases = self.releases.collect(context) or {}
        print(f"ReleaseCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        contributors = self.contributors.collect(context) or {}
        print(f"ContributorCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        issues = self.issues.collect(context) or {}
        print(f"IssueCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        prs = self.prs.collect(context) or {}
        print(f"PRCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        popularity = self.popularity.collect(context) or {}
        print(f"PopularityCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        workflow = self.workflow.collect(context) or {}
        print(f"WorkflowCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        package_manifest = self.package_manifest.collect(context) or {}
        print(f"PackageManifestCollector: {time.perf_counter() - t:.2f}s")

        t = time.perf_counter()
        file_extensions = self.file_extensions.collect(context) or []
        print(f"FileExtensionCollector: {time.perf_counter() - t:.2f}s")

        print(f"\nTOTAL: {time.perf_counter() - start:.2f}s")

        ######################################################
        # Final sample
        ######################################################

        return {

            "full_name":
                context.repo_data["full_name"],

            "owner":
                owner,

            "repo":
                repo,

            "package":
                package,

            "label":
                label,

            "file_extensions":
                file_extensions,

            "metrics": {

                "maintenance":
                    maintenance,

                "releases":
                    releases,

                "contributors":
                    contributors,

                "issues":
                    issues,

                "prs":
                    prs,

                "popularity":
                    popularity,

                "workflow":
                    workflow,

                "security_governance":
                    package_manifest.get(
                        "security_governance",
                        {}
                    ),

                "install_script":
                    package_manifest.get(
                        "install_script",
                        {}
                    ),
            },
        }