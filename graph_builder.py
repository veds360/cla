from collections import defaultdict

from feature_extractor import (
    extract_security,
    extract_activity,
    extract_community,
    extract_popularity,
)


class GraphBuilder:

    def __init__(self, mapper):

        self.mapper = mapper

        # --------------------------------------------------
        # Numerical node features
        # --------------------------------------------------

        self.node_features = {

            "repo": [],

            "security": [],

            "activity": [],

            "community": [],

            "popularity": [],

            # Text-based nodes.
            # Their features are added later
            # using SentenceTransformer embeddings.

            "package": [],

            "user": [],

            "filetype": [],
        }

        self.labels = []

        # --------------------------------------------------
        # Edge dictionary
        # --------------------------------------------------

        self.edges = defaultdict(
            lambda: [[], []]
        )

    ##########################################################

    def add_edge(
        self,
        src_type,
        relation,
        dst_type,
        src,
        dst,
    ):

        self.edges[
            (
                src_type,
                relation,
                dst_type,
            )
        ][0].append(src)

        self.edges[
            (
                src_type,
                relation,
                dst_type,
            )
        ][1].append(dst)

    ##########################################################

    def add_bidirectional(
        self,
        src_type,
        relation,
        dst_type,
        reverse_relation,
        src,
        dst,
    ):

        self.add_edge(
            src_type,
            relation,
            dst_type,
            src,
            dst,
        )

        self.add_edge(
            dst_type,
            reverse_relation,
            src_type,
            dst,
            src,
        )

    ##########################################################

    def build(self, dataset):

        # Reset everything so that build()
        # can safely be called again.

        self.node_features = {

            "repo": [],

            "security": [],

            "activity": [],

            "community": [],

            "popularity": [],

            "package": [],

            "user": [],

            "filetype": [],
        }

        self.labels = []

        self.edges = defaultdict(
            lambda: [[], []]
        )

        ######################################################
        # Process repositories
        ######################################################

        for repo in dataset:

            metrics = repo["metrics"]

            ##################################################
            # Repository
            ##################################################

            repo_idx = self.mapper.repo(
                repo["full_name"]
            )

            # No [1.0] anymore.
            # Repository embeddings are added later.

            self.labels.append(
                repo["label"]
            )

            ##################################################
            # Security
            ##################################################

            sec_idx = len(
                self.node_features["security"]
            )

            self.node_features[
                "security"
            ].append(
                extract_security(metrics)
            )

            self.add_bidirectional(
                "repo",
                "has_security",
                "security",
                "belongs_to",
                repo_idx,
                sec_idx,
            )

            ##################################################
            # Activity
            ##################################################

            act_idx = len(
                self.node_features["activity"]
            )

            self.node_features[
                "activity"
            ].append(
                extract_activity(metrics)
            )

            self.add_bidirectional(
                "repo",
                "has_activity",
                "activity",
                "belongs_to",
                repo_idx,
                act_idx,
            )

            ##################################################
            # Community
            ##################################################

            comm_idx = len(
                self.node_features["community"]
            )

            self.node_features[
                "community"
            ].append(
                extract_community(metrics)
            )

            self.add_bidirectional(
                "repo",
                "has_community",
                "community",
                "belongs_to",
                repo_idx,
                comm_idx,
            )

            ##################################################
            # Popularity
            ##################################################

            pop_idx = len(
                self.node_features["popularity"]
            )

            self.node_features[
                "popularity"
            ].append(
                extract_popularity(metrics)
            )

            self.add_bidirectional(
                "repo",
                "has_popularity",
                "popularity",
                "belongs_to",
                repo_idx,
                pop_idx,
            )

            ##################################################
            # Package
            ##################################################

            pkg_idx = self.mapper.package(
                repo["package"]
            )

            # Ensure node list is large enough.
            while len(
                self.node_features["package"]
            ) <= pkg_idx:

                self.node_features[
                    "package"
                ].append([])

            self.add_bidirectional(
                "repo",
                "uses_package",
                "package",
                "used_by",
                repo_idx,
                pkg_idx,
            )

            ##################################################
            # User / Owner
            ##################################################

            user_idx = self.mapper.user(
                repo["owner"]
            )

            while len(
                self.node_features["user"]
            ) <= user_idx:

                self.node_features[
                    "user"
                ].append([])

            self.add_bidirectional(
                "repo",
                "owned_by",
                "user",
                "owns",
                repo_idx,
                user_idx,
            )

            ##################################################
            # File extensions
            ##################################################

            for ext in repo.get(
                "file_extensions",
                [],
            ):

                file_idx = self.mapper.filetype(
                    ext
                )

                while len(
                    self.node_features[
                        "filetype"
                    ]
                ) <= file_idx:

                    self.node_features[
                        "filetype"
                    ].append([])

                self.add_bidirectional(
                    "repo",
                    "contains",
                    "filetype",
                    "present_in",
                    repo_idx,
                    file_idx,
                )

        ######################################################

        return (
            self.node_features,
            self.edges,
            self.labels,
        )