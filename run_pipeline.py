# # run_pipeline.py

# import json
# import os
# import torch

# from node_mapper import NodeMapper
# from graph_builder import GraphBuilder
# from text_embedding import TextEmbeddingGenerator
# from build_graph import HeteroGraphBuilder


# # ============================================================
# # Configuration
# # ============================================================

# DATASET_PATH = "collector/test_dataset.json"

# EMBEDDING_DIR = "embeddings"

# GRAPH_PATH = "graph.pt"


# # ============================================================
# # Utility
# # ============================================================

# def embeddings_exist():

#     required_files = [
#         "repo_embeddings.pt",
#         "package_embeddings.pt",
#         "user_embeddings.pt",
#         "filetype_embeddings.pt",
#     ]

#     for filename in required_files:

#         path = os.path.join(
#             EMBEDDING_DIR,
#             filename,
#         )

#         if not os.path.exists(path):

#             return False

#     return True


# # ============================================================
# # 1. Load Dataset
# # ============================================================

# print("=" * 60)
# print("STEP 1: Loading Dataset")
# print("=" * 60)


# with open(
#     DATASET_PATH,
#     "r",
#     encoding="utf-8",
# ) as f:

#     dataset = json.load(f)


# print(
#     f"Repositories loaded: {len(dataset)}"
# )


# # ============================================================
# # 2. Build Node Mappings
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 2: Building Node Mappings")
# print("=" * 60)


# mapper = NodeMapper()

# graph_builder = GraphBuilder(
#     mapper
# )


# # We only need this call here to populate
# # repo/package/user/filetype mappings.
# #
# # The numerical features and graph topology
# # are not saved from this temporary builder.

# graph_builder.build(
#     dataset
# )


# print(
#     f"Repositories : {len(mapper.repo_names)}"
# )

# print(
#     f"Packages     : {len(mapper.package_names)}"
# )

# print(
#     f"Users        : {len(mapper.user_names)}"
# )

# print(
#     f"File types   : {len(mapper.filetype_names)}"
# )


# # ============================================================
# # 3. Generate Text Embeddings
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 3: Text Embeddings")
# print("=" * 60)


# if embeddings_exist():

#     print(
#         "Existing embeddings found."
#     )

#     print(
#         "Skipping SentenceTransformer generation."
#     )

# else:

#     print(
#         "Embeddings not found."
#     )

#     print(
#         "Generating 384-dimensional text embeddings..."
#     )


#     generator = TextEmbeddingGenerator(
#         model_name="all-MiniLM-L6-v2"
#     )


#     embeddings = generator.generate_all(
#         dataset,
#         mapper,
#     )


#     generator.save_embeddings(
#         embeddings,
#         output_dir=EMBEDDING_DIR,
#     )


#     print(
#         "Text embeddings generated successfully."
#     )


# # ============================================================
# # 4. Build Final Heterogeneous Graph
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 4: Building Heterogeneous Graph")
# print("=" * 60)


# hetero_builder = HeteroGraphBuilder(
#     embedding_dir=EMBEDDING_DIR
# )


# data = hetero_builder.build(
#     dataset
# )


# # ============================================================
# # 5. Inspect Graph
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 5: Graph Information")
# print("=" * 60)


# print("\nNode Types:")

# for node_type in data.node_types:

#     print(
#         f"  {node_type:12s} "
#         f"{tuple(data[node_type].x.shape)}"
#     )


# print("\nEdge Types:")

# for edge_type in data.edge_types:

#     edge_index = data[edge_type].edge_index

#     print(
#         f"  {edge_type} "
#         f"-> {edge_index.shape[1]} edges"
#     )


# # ============================================================
# # 6. Verify Node Feature Dimensions
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 6: Feature Dimension Check")
# print("=" * 60)


# expected_dimensions = {

#     "repo": 384,

#     "package": 384,

#     "user": 384,

#     "filetype": 384,

#     "security": 12,

#     "activity": 10,

#     "community": 10,

#     "popularity": 7,
# }


# for node_type, expected_dim in expected_dimensions.items():

#     actual_dim = data[node_type].x.shape[1]

#     status = (
#         "OK"
#         if actual_dim == expected_dim
#         else "ERROR"
#     )

#     print(
#         f"{node_type:12s}: "
#         f"{actual_dim:3d} dimensions "
#         f"(expected {expected_dim:3d}) "
#         f"[{status}]"
#     )


# # ============================================================
# # 7. Save Final Graph
# # ============================================================

# print("\n" + "=" * 60)
# print("STEP 7: Saving Graph")
# print("=" * 60)


# torch.save(
#     data,
#     GRAPH_PATH,
# )


# print(
#     f"Graph saved to: {GRAPH_PATH}"
# )


# # ============================================================
# # 8. Final Summary
# # ============================================================

# print("\n" + "=" * 60)
# print("PIPELINE COMPLETED")
# print("=" * 60)


# print(
#     f"""
# Dataset:
#     {DATASET_PATH}

# Embeddings:
#     {EMBEDDING_DIR}/

# Graph:
#     {GRAPH_PATH}

# The saved graph contains:

#     repo          -> 384-d text embedding
#     package       -> 384-d text embedding
#     user          -> 384-d text embedding
#     filetype      -> 384-d text embedding

#     security      -> 13-d normalized numerical features
#     activity      -> 10-d normalized numerical features
#     community     -> 10-d normalized numerical features
#     popularity    -> 7-d normalized numerical features

# Next stage:

#     graph.pt
#        |
#        v
#     InputEncoder
#        |
#        v
#     All node types -> 128-d
#        |
#        v
#     CLA / Heterogeneous GNN
#        |
#        v
#     Attention
#        |
#        v
#     Repository classification
# """
# )





# run_pipeline.py

import json
import os
import random

import torch

from node_mapper import NodeMapper
from graph_builder import GraphBuilder
from text_embedding import TextEmbeddingGenerator
from build_graph import HeteroGraphBuilder


# ============================================================
# Configuration
# ============================================================

DATASET_PATH = "collector/test_dataset.json"

EMBEDDING_DIR = "embeddings"

GRAPH_PATH = "graph.pt"

SEED = 42

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15


# ============================================================
# Reproducibility
# ============================================================

random.seed(SEED)

torch.manual_seed(
    SEED
)


# ============================================================
# Utility
# ============================================================

def embeddings_exist():

    required_files = [

        "repo_embeddings.pt",

        "package_embeddings.pt",

        "user_embeddings.pt",

        "filetype_embeddings.pt",

    ]

    for filename in required_files:

        path = os.path.join(
            EMBEDDING_DIR,
            filename,
        )

        if not os.path.exists(path):

            return False

    return True


# ============================================================
# Repository Split
# ============================================================

def create_repository_split(
    num_repositories,
    train_ratio=TRAIN_RATIO,
    val_ratio=VAL_RATIO,
    test_ratio=TEST_RATIO,
    seed=SEED,
):

    if abs(
        train_ratio
        + val_ratio
        + test_ratio
        - 1.0
    ) > 1e-6:

        raise ValueError(
            "Train, validation, and test ratios "
            "must sum to 1.0."
        )

    generator = torch.Generator()

    generator.manual_seed(
        seed
    )

    shuffled_ids = torch.randperm(
        num_repositories,
        generator=generator,
    ).tolist()

    train_end = int(
        num_repositories
        * train_ratio
    )

    val_end = (
        train_end
        + int(
            num_repositories
            * val_ratio
        )
    )

    train_ids = shuffled_ids[
        :train_end
    ]

    val_ids = shuffled_ids[
        train_end:val_end
    ]

    test_ids = shuffled_ids[
        val_end:
    ]

    return (
        train_ids,
        val_ids,
        test_ids,
    )


# ============================================================
# Main
# ============================================================

print(
    "=" * 60
)

print(
    "STEP 1: Loading Dataset"
)

print(
    "=" * 60
)


with open(
    DATASET_PATH,
    "r",
    encoding="utf-8",
) as f:

    dataset = json.load(
        f
    )


print(
    f"Repositories loaded: "
    f"{len(dataset)}"
)


# ============================================================
# 2. Build Node Mappings
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 2: Building Node Mappings"
)

print(
    "=" * 60
)


mapper = NodeMapper()

graph_builder = GraphBuilder(
    mapper
)


# Populate mappings.

graph_builder.build(
    dataset
)


print(
    f"Repositories : "
    f"{len(mapper.repo_names)}"
)

print(
    f"Packages     : "
    f"{len(mapper.package_names)}"
)

print(
    f"Users        : "
    f"{len(mapper.user_names)}"
)

print(
    f"File types   : "
    f"{len(mapper.filetype_names)}"
)


# ============================================================
# 3. Repository Train / Val / Test Split
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 3: Repository Train / Val / Test Split"
)

print(
    "=" * 60
)


num_repositories = len(
    mapper.repo_names
)


(
    train_repo_ids,
    val_repo_ids,
    test_repo_ids,
) = create_repository_split(
    num_repositories
)


print(
    f"Train repositories: "
    f"{len(train_repo_ids)}"
)

print(
    f"Validation repositories: "
    f"{len(val_repo_ids)}"
)

print(
    f"Test repositories: "
    f"{len(test_repo_ids)}"
)


print(
    "\nTrain IDs:",
    train_repo_ids,
)

print(
    "Validation IDs:",
    val_repo_ids,
)

print(
    "Test IDs:",
    test_repo_ids,
)


# ============================================================
# 4. Generate Text Embeddings
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 4: Text Embeddings"
)

print(
    "=" * 60
)


if embeddings_exist():

    print(
        "Existing embeddings found."
    )

    print(
        "Skipping SentenceTransformer generation."
    )

else:

    print(
        "Embeddings not found."
    )

    print(
        "Generating 384-dimensional text embeddings..."
    )

    generator = TextEmbeddingGenerator(
        model_name="all-MiniLM-L6-v2"
    )

    embeddings = generator.generate_all(
        dataset,
        mapper,
    )

    generator.save_embeddings(
        embeddings,
        output_dir=EMBEDDING_DIR,
    )

    print(
        "Text embeddings generated successfully."
    )


# ============================================================
# 5. Build Full Heterogeneous Graph
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 5: Building Full Heterogeneous Graph"
)

print(
    "=" * 60
)


hetero_builder = HeteroGraphBuilder(
    embedding_dir=EMBEDDING_DIR
)


# IMPORTANT:
#
# The full graph is retained.
#
# This is the transductive setup:
#
#     Full graph topology
#          |
#          +---- Train repositories
#          |
#          +---- Validation repositories
#          |
#          +---- Test repositories
#
# The split is performed at the repository level.
#
# Labels from validation/test repositories are NOT used
# during training.


data = hetero_builder.build(
    dataset,
    train_repo_ids=train_repo_ids,
)


# ============================================================
# 6. Create Repository Masks
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 6: Creating Repository Masks"
)

print(
    "=" * 60
)


num_repos = data[
    "repo"
].x.shape[0]


train_mask = torch.zeros(
    num_repos,
    dtype=torch.bool,
)

val_mask = torch.zeros(
    num_repos,
    dtype=torch.bool,
)

test_mask = torch.zeros(
    num_repos,
    dtype=torch.bool,
)


train_mask[
    train_repo_ids
] = True

val_mask[
    val_repo_ids
] = True

test_mask[
    test_repo_ids
] = True


data[
    "repo"
].train_mask = train_mask

data[
    "repo"
].val_mask = val_mask

data[
    "repo"
].test_mask = test_mask


print(
    "Train mask:",
    train_mask.sum().item()
)

print(
    "Validation mask:",
    val_mask.sum().item()
)

print(
    "Test mask:",
    test_mask.sum().item()
)


# ============================================================
# 7. Store Explicit Repository ID Splits
# ============================================================

data[
    "repo"
].train_ids = torch.tensor(
    train_repo_ids,
    dtype=torch.long,
)

data[
    "repo"
].val_ids = torch.tensor(
    val_repo_ids,
    dtype=torch.long,
)

data[
    "repo"
].test_ids = torch.tensor(
    test_repo_ids,
    dtype=torch.long,
)


# ============================================================
# 8. Inspect Graph
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 8: Graph Information"
)

print(
    "=" * 60
)


print(
    "\nNode Types:"
)


for node_type in data.node_types:

    print(
        f"  {node_type:12s} "
        f"{tuple(data[node_type].x.shape)}"
    )


print(
    "\nEdge Types:"
)


for edge_type in data.edge_types:

    edge_index = data[
        edge_type
    ].edge_index

    print(
        f"  {edge_type} "
        f"-> {edge_index.shape[1]} edges"
    )


# ============================================================
# 9. Verify Node Feature Dimensions
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 9: Feature Dimension Check"
)

print(
    "=" * 60
)


expected_dimensions = {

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
) in expected_dimensions.items():

    actual_dim = data[
        node_type
    ].x.shape[1]

    status = (

        "OK"

        if actual_dim
        == expected_dim

        else "ERROR"

    )

    print(

        f"{node_type:12s}: "

        f"{actual_dim:3d} dimensions "

        f"(expected "
        f"{expected_dim:3d}) "

        f"[{status}]"

    )


# ============================================================
# 10. Save Final Graph
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "STEP 10: Saving Graph"
)

print(
    "=" * 60
)


torch.save(
    data,
    GRAPH_PATH,
)


print(
    f"Graph saved to: "
    f"{GRAPH_PATH}"
)


# ============================================================
# 11. Final Summary
# ============================================================

print(
    "\n"
    + "=" * 60
)

print(
    "PIPELINE COMPLETED"
)

print(
    "=" * 60
)


print(
    f"""
Dataset:
    {DATASET_PATH}

Embeddings:
    {EMBEDDING_DIR}/

Graph:
    {GRAPH_PATH}

Repository split:
    Train      : {len(train_repo_ids)}
    Validation : {len(val_repo_ids)}
    Test       : {len(test_repo_ids)}

The saved graph contains:

    repo          -> 384-d text embedding
    package       -> 384-d text embedding
    user          -> 384-d text embedding
    filetype      -> 384-d text embedding

    security      -> 12-d numerical features
    activity      -> 10-d numerical features
    community     -> 10-d numerical features
    popularity    -> 7-d numerical features

Repository masks:

    repo.train_mask
    repo.val_mask
    repo.test_mask

Repository IDs:

    repo.train_ids
    repo.val_ids
    repo.test_ids

Next stage:

    graph.pt
       |
       v
    CLA-HG Subgraph Sampling
       |
       v
    Input Encoder
       |
       v
    Heterogeneous GNN
       |
       v
    Contrastive Learning
       |
       v
    Repository Embedding
       |
       v
    Classification
"""
)