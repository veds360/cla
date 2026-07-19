# import os

# import torch
# from torch_geometric.data import HeteroData

# from node_mapper import NodeMapper
# from graph_builder import GraphBuilder
# from normalize import FeatureNormalizer


# class HeteroGraphBuilder:

#     def __init__(
#         self,
#         embedding_dir="embeddings",
#     ):

#         self.mapper = NodeMapper()

#         self.graph_builder = GraphBuilder(
#             self.mapper
#         )

#         self.normalizer = FeatureNormalizer()

#         self.embedding_dir = embedding_dir

#     ##########################################################

#     def load_embeddings(self):

#         embeddings = {}

#         text_node_types = [
#             "repo",
#             "package",
#             "user",
#             "filetype",
#         ]

#         for node_type in text_node_types:

#             path = os.path.join(
#                 self.embedding_dir,
#                 f"{node_type}_embeddings.pt",
#             )

#             if not os.path.exists(path):

#                 raise FileNotFoundError(
#                     f"Embedding file not found: {path}"
#                 )

#             embeddings[node_type] = torch.load(
#                 path,
#                 map_location="cpu",
#                 weights_only=True,
#             ).float()

#         return embeddings

#     ##########################################################

#     def validate_embeddings(
#         self,
#         embeddings,
#     ):

#         ######################################################
#         # Verify node counts
#         ######################################################

#         expected_counts = {

#             "repo": len(
#                 self.mapper.repo_names
#             ),

#             "package": len(
#                 self.mapper.package_names
#             ),

#             "user": len(
#                 self.mapper.user_names
#             ),

#             "filetype": len(
#                 self.mapper.filetype_names
#             ),
#         }

#         ######################################################

#         for node_type, expected_count in (
#             expected_counts.items()
#         ):

#             actual_count = embeddings[
#                 node_type
#             ].shape[0]

#             if actual_count != expected_count:

#                 raise ValueError(

#                     f"Embedding count mismatch "
#                     f"for '{node_type}': "

#                     f"expected {expected_count}, "

#                     f"got {actual_count}"
#                 )

#         ######################################################
#         # Verify embedding dimensions
#         ######################################################

#         for node_type, embedding in (
#             embeddings.items()
#         ):

#             if embedding.ndim != 2:

#                 raise ValueError(

#                     f"{node_type} embeddings "
#                     f"must be 2D, got shape "
#                     f"{embedding.shape}"
#                 )

#             if embedding.shape[1] != 384:

#                 raise ValueError(

#                     f"{node_type} embeddings "
#                     f"must have dimension 384, "
#                     f"got {embedding.shape[1]}"
#                 )

#     ##########################################################

#     def build(self, dataset):

#         ######################################################
#         # 1. Build graph topology
#         #    and numerical features
#         ######################################################

#         (
#             node_features,
#             edges,
#             labels,
#         ) = self.graph_builder.build(
#             dataset
#         )

#         ######################################################
#         # 2. Normalize numerical features
#         ######################################################

#         node_features = (
#             self.normalizer.fit_transform(
#                 node_features
#             )
#         )

#         ######################################################
#         # 3. Load text embeddings
#         ######################################################

#         embeddings = (
#             self.load_embeddings()
#         )

#         ######################################################
#         # 4. Validate alignment
#         ######################################################

#         self.validate_embeddings(
#             embeddings
#         )

#         ######################################################
#         # 5. Assign text embeddings
#         ######################################################

#         node_features["repo"] = (
#             embeddings["repo"].tolist()
#         )

#         node_features["package"] = (
#             embeddings["package"].tolist()
#         )

#         node_features["user"] = (
#             embeddings["user"].tolist()
#         )

#         node_features["filetype"] = (
#             embeddings["filetype"].tolist()
#         )

#         ######################################################
#         # 6. Create HeteroData
#         ######################################################

#         data = HeteroData()

#         ######################################################
#         # 7. Add node features
#         ######################################################

#         for node_type, features in (
#             node_features.items()
#         ):

#             data[node_type].x = torch.tensor(
#                 features,
#                 dtype=torch.float32,
#             )

#         ######################################################
#         # 8. Add edges
#         ######################################################

#         for (
#             edge_type,
#             edge_index,
#         ) in edges.items():

#             data[edge_type].edge_index = (
#                 torch.tensor(
#                     edge_index,
#                     dtype=torch.long,
#                 )
#             )

#         ######################################################
#         # 9. Add repository labels
#         ######################################################

#         data["repo"].y = torch.tensor(
#             labels,
#             dtype=torch.long,
#         )

#         ######################################################
#         # 10. Add node names
#         ######################################################

#         data["repo"].names = (
#             self.mapper.repo_names
#         )

#         data["package"].names = (
#             self.mapper.package_names
#         )

#         data["user"].names = (
#             self.mapper.user_names
#         )

#         data["filetype"].names = (
#             self.mapper.filetype_names
#         )

#         ######################################################
#         # 11. Sanity checks
#         ######################################################

#         expected_dims = {

#             "repo": 384,

#             "package": 384,

#             "user": 384,

#             "filetype": 384,

#             "security": 12,

#             "activity": 10,

#             "community": 10,

#             "popularity": 7,
#         }

#         for node_type, expected_dim in (
#             expected_dims.items()
#         ):

#             actual_dim = (
#                 data[node_type]
#                 .x
#                 .shape[1]
#             )

#             if actual_dim != expected_dim:

#                 raise ValueError(

#                     f"Unexpected feature dimension "
#                     f"for {node_type}: "

#                     f"expected {expected_dim}, "

#                     f"got {actual_dim}"
#                 )

#         ######################################################

#         return data



















# build_graph.py

import os

import torch
from torch_geometric.data import HeteroData

from node_mapper import NodeMapper
from graph_builder import GraphBuilder
from normalize import FeatureNormalizer


class HeteroGraphBuilder:

    def __init__(
        self,
        embedding_dir="embeddings",
    ):

        self.mapper = NodeMapper()

        self.graph_builder = GraphBuilder(
            self.mapper
        )

        self.normalizer = FeatureNormalizer()

        self.embedding_dir = embedding_dir

    # ==========================================================
    # Load Text Embeddings
    # ==========================================================

    def load_embeddings(self):

        embeddings = {}

        text_node_types = [

            "repo",

            "package",

            "user",

            "filetype",

        ]

        for node_type in text_node_types:

            path = os.path.join(

                self.embedding_dir,

                f"{node_type}_embeddings.pt",

            )

            if not os.path.exists(path):

                raise FileNotFoundError(

                    f"Embedding file not found: "
                    f"{path}"

                )

            embeddings[node_type] = torch.load(

                path,

                map_location="cpu",

                weights_only=True,

            ).float()

        return embeddings

    # ==========================================================
    # Validate Embeddings
    # ==========================================================

    def validate_embeddings(
        self,
        embeddings,
    ):

        expected_counts = {

            "repo": len(
                self.mapper.repo_names
            ),

            "package": len(
                self.mapper.package_names
            ),

            "user": len(
                self.mapper.user_names
            ),

            "filetype": len(
                self.mapper.filetype_names
            ),

        }

        # ------------------------------------------------------
        # Check number of embeddings
        # ------------------------------------------------------

        for (
            node_type,
            expected_count,
        ) in expected_counts.items():

            actual_count = embeddings[
                node_type
            ].shape[0]

            if actual_count != expected_count:

                raise ValueError(

                    f"Embedding count mismatch "
                    f"for '{node_type}': "

                    f"expected {expected_count}, "

                    f"got {actual_count}"

                )

        # ------------------------------------------------------
        # Check embedding dimensions
        # ------------------------------------------------------

        for (
            node_type,
            embedding,
        ) in embeddings.items():

            if embedding.ndim != 2:

                raise ValueError(

                    f"{node_type} embeddings "
                    f"must be 2D. "

                    f"Got shape: "
                    f"{embedding.shape}"

                )

            if embedding.shape[1] != 384:

                raise ValueError(

                    f"{node_type} embeddings "
                    f"must have dimension 384. "

                    f"Got "
                    f"{embedding.shape[1]}"

                )

    # ==========================================================
    # Fit Normalizer on Training Repositories ONLY
    # ==========================================================

    def fit_normalizer_on_training_data(
        self,
        node_features,
        train_repo_ids,
    ):

        """
        Fit numerical feature scalers using ONLY
        the numerical features associated with training
        repositories.

        Current graph design:

            repo -> security
            repo -> activity
            repo -> community
            repo -> popularity

        Each repository has exactly one node of each
        numerical type.

        Therefore, the numerical node index is aligned
        with the repository index.

        Example:

            repo 0 -> security 0
            repo 1 -> security 1
            repo 2 -> security 2

        Therefore, training repository IDs can be used
        to select training numerical nodes.
        """

        train_repo_ids = [

            int(repo_id)

            for repo_id in train_repo_ids

        ]

        # ------------------------------------------------------
        # Validate repository IDs
        # ------------------------------------------------------

        num_repositories = len(
            node_features["repo"]
        )

        for repo_id in train_repo_ids:

            if (
                repo_id < 0
                or repo_id >= num_repositories
            ):

                raise ValueError(

                    f"Invalid training repository ID: "
                    f"{repo_id}"

                )

        # ------------------------------------------------------
        # Extract training-only numerical features
        # ------------------------------------------------------

        train_features = {}

        numerical_node_types = [

            "security",

            "activity",

            "community",

            "popularity",

        ]

        for node_type in numerical_node_types:

            features = node_features[
                node_type
            ]

            train_features[
                node_type
            ] = [

                features[
                    repo_id
                ]

                for repo_id
                in train_repo_ids

            ]

        # ------------------------------------------------------
        # Fit scalers ONLY on training data
        # ------------------------------------------------------

        self.normalizer.fit(
            train_features
        )

        return self

    # ==========================================================
    # Transform Full Graph Numerical Features
    # ==========================================================

    def transform_full_graph_features(
        self,
        node_features,
    ):

        """
        Transform all numerical nodes using scalers
        that were fitted ONLY on training data.
        """

        return self.normalizer.transform(
            node_features
        )

    # ==========================================================
    # Build Graph
    # ==========================================================

    def build(
        self,
        dataset,
        train_repo_ids=None,
    ):

        # ======================================================
        # 1. Build full graph topology
        #    and raw numerical features
        # ======================================================

        (
            node_features,
            edges,
            labels,
        ) = self.graph_builder.build(
            dataset
        )

        # ======================================================
        # 2. Normalize numerical features
        # ======================================================

        if train_repo_ids is None:

            raise ValueError(

                "train_repo_ids must be provided. "

                "Normalization must be fitted "
                "using training repositories only."

            )

        # ------------------------------------------------------
        # Fit scaler ONLY on training repositories
        # ------------------------------------------------------

        self.fit_normalizer_on_training_data(

            node_features,

            train_repo_ids,

        )

        # ------------------------------------------------------
        # Transform full graph using training scalers
        # ------------------------------------------------------

        node_features = (
            self.transform_full_graph_features(
                node_features
            )
        )

        # ======================================================
        # 3. Load text embeddings
        # ======================================================

        embeddings = (
            self.load_embeddings()
        )

        # ======================================================
        # 4. Validate embedding alignment
        # ======================================================

        self.validate_embeddings(
            embeddings
        )

        # ======================================================
        # 5. Assign text embeddings
        # ======================================================

        node_features[
            "repo"
        ] = embeddings[
            "repo"
        ].tolist()

        node_features[
            "package"
        ] = embeddings[
            "package"
        ].tolist()

        node_features[
            "user"
        ] = embeddings[
            "user"
        ].tolist()

        node_features[
            "filetype"
        ] = embeddings[
            "filetype"
        ].tolist()

        # ======================================================
        # 6. Create HeteroData
        # ======================================================

        data = HeteroData()

        # ======================================================
        # 7. Add node features
        # ======================================================

        for (
            node_type,
            features,
        ) in node_features.items():

            data[
                node_type
            ].x = torch.tensor(

                features,

                dtype=torch.float32,

            )

        # ======================================================
        # 8. Add edges
        # ======================================================

        for (
            edge_type,
            edge_index,
        ) in edges.items():

            data[
                edge_type
            ].edge_index = torch.tensor(

                edge_index,

                dtype=torch.long,

            )

        # ======================================================
        # 9. Add repository labels
        # ======================================================

        data[
            "repo"
        ].y = torch.tensor(

            labels,

            dtype=torch.long,

        )

        # ======================================================
        # 10. Add node names
        # ======================================================

        data[
            "repo"
        ].names = (

            self.mapper.repo_names

        )

        data[
            "package"
        ].names = (

            self.mapper.package_names

        )

        data[
            "user"
        ].names = (

            self.mapper.user_names

        )

        data[
            "filetype"
        ].names = (

            self.mapper.filetype_names

        )

        # ======================================================
        # 11. Sanity Checks
        # ======================================================

        expected_dims = {

            "repo": 384,

            "package": 384,

            "user": 384,

            "filetype": 384,

            "security": 12,

            "activity": 10,

            "community": 10,

            "popularity": 7,

        }

        for (
            node_type,
            expected_dim,
        ) in expected_dims.items():

            actual_dim = (

                data[
                    node_type
                ].x.shape[1]

            )

            if (
                actual_dim
                != expected_dim
            ):

                raise ValueError(

                    f"Unexpected feature dimension "
                    f"for {node_type}: "

                    f"expected {expected_dim}, "

                    f"got {actual_dim}"

                )

        # ======================================================
        # 12. Verify scaler was fitted
        # ======================================================

        for node_type in [

            "security",

            "activity",

            "community",

            "popularity",

        ]:

            if (
                node_type
                not in self.normalizer.scalers
            ):

                raise ValueError(

                    f"Missing fitted scaler for "
                    f"node type: {node_type}"

                )

        # ======================================================
        # Return Full Graph
        # ======================================================

        return data

