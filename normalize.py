# import numpy as np
# from sklearn.preprocessing import StandardScaler


# class FeatureNormalizer:

#     def __init__(self):

#         self.scalers = {}

#         self.numeric_nodes = [
#             "security",
#             "activity",
#             "community",
#             "popularity",
#         ]

#     ##########################################################

#     def fit(self, node_features):

#         for node_type in self.numeric_nodes:

#             if node_type not in node_features:
#                 continue

#             if len(node_features[node_type]) == 0:
#                 continue

#             features = np.asarray(
#                 node_features[node_type],
#                 dtype=np.float32,
#             )

#             scaler = StandardScaler()

#             scaler.fit(features)

#             self.scalers[node_type] = scaler

#         return self

#     ##########################################################

#     def transform(self, node_features):

#         transformed = dict(node_features)

#         for node_type in self.numeric_nodes:

#             if node_type not in self.scalers:
#                 continue

#             if len(transformed[node_type]) == 0:
#                 continue

#             features = np.asarray(
#                 transformed[node_type],
#                 dtype=np.float32,
#             )

#             transformed[node_type] = (
#                 self.scalers[node_type]
#                 .transform(features)
#                 .tolist()
#             )

#         return transformed

#     ##########################################################

#     def fit_transform(self, node_features):

#         self.fit(node_features)

#         return self.transform(node_features)

#     ##########################################################

#     def transform_single(
#         self,
#         node_type,
#         features,
#     ):

#         if node_type not in self.scalers:

#             raise ValueError(
#                 f"No scaler fitted for node type: {node_type}"
#             )

#         features = np.asarray(
#             features,
#             dtype=np.float32,
#         )

#         return self.scalers[node_type].transform(
#             features
#         )


# #leakae?


import numpy as np
from sklearn.preprocessing import StandardScaler


class FeatureNormalizer:

    """
    Normalizes numerical node features.

    IMPORTANT:
    Scalers must be fitted ONLY on training data.

    Workflow:

        normalizer.fit(train_features)

        train_features = normalizer.transform(train_features)
        val_features   = normalizer.transform(val_features)
        test_features  = normalizer.transform(test_features)

    The same scaler learned from training data is reused
    for validation and test data.
    """

    def __init__(self):

        self.scalers = {}

        self.numeric_nodes = [
            "security",
            "activity",
            "community",
            "popularity",
        ]

    # ======================================================
    # FIT
    # ======================================================

    def fit(self, node_features):

        """
        Fit one StandardScaler per numerical node type.

        IMPORTANT:
        node_features passed here MUST come only from
        the training split.
        """

        for node_type in self.numeric_nodes:

            if node_type not in node_features:
                continue

            features = node_features[node_type]

            if features is None:
                continue

            if len(features) == 0:
                continue

            features = np.asarray(
                features,
                dtype=np.float32,
            )

            if features.ndim != 2:
                raise ValueError(
                    f"Features for '{node_type}' "
                    f"must be 2D. "
                    f"Got shape: {features.shape}"
                )

            scaler = StandardScaler()

            # FIT ONLY ON TRAINING DATA
            scaler.fit(features)

            self.scalers[node_type] = scaler

        return self

    # ======================================================
    # TRANSFORM
    # ======================================================

    def transform(self, node_features):

        """
        Transform features using scalers already fitted
        on training data.
        """

        transformed = dict(node_features)

        for node_type in self.numeric_nodes:

            if node_type not in self.scalers:
                continue

            if node_type not in transformed:
                continue

            features = transformed[node_type]

            if features is None:
                continue

            if len(features) == 0:
                continue

            features = np.asarray(
                features,
                dtype=np.float32,
            )

            if features.ndim != 2:
                raise ValueError(
                    f"Features for '{node_type}' "
                    f"must be 2D. "
                    f"Got shape: {features.shape}"
                )

            transformed[node_type] = (
                self.scalers[node_type]
                .transform(features)
                .tolist()
            )

        return transformed

    # ======================================================
    # FIT + TRANSFORM
    # ======================================================

    def fit_transform(
        self,
        node_features,
    ):

        """
        Convenience function.

        ONLY use this when node_features contains
        TRAINING data.
        """

        self.fit(node_features)

        return self.transform(
            node_features
        )

    # ======================================================
    # TRANSFORM SINGLE
    # ======================================================

    def transform_single(
        self,
        node_type,
        features,
    ):

        """
        Transform individual feature rows using
        the scaler fitted on training data.
        """

        if node_type not in self.scalers:

            raise ValueError(
                f"No scaler fitted for node type: "
                f"{node_type}"
            )

        features = np.asarray(
            features,
            dtype=np.float32,
        )

        if features.ndim == 1:

            features = features.reshape(
                1,
                -1,
            )

        return self.scalers[
            node_type
        ].transform(
            features
        )