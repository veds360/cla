import torch

from hybrid_sampler import CLAHGHybridSampler


# ============================================================
# Configuration
# ============================================================

GRAPH_PATH = "graph.pt"

# Number of root repositories to test
NUM_ROOTS = 4

# CLA-HG sampling settings
FIRST_HOP = 10
SECOND_HOP = 5

RESTART_PROB = 0.5
WALK_LENGTH = 10
WALKS_PER_ROOT = 5

SEED = 42


# ============================================================
# 1. Load Graph
# ============================================================

print("=" * 70)
print("STEP 1: Loading Graph")
print("=" * 70)

data = torch.load(
    GRAPH_PATH,
    map_location="cpu",
    weights_only=False,
)

print("\nOriginal Graph")
print("-" * 70)

print(
    "Node types:",
    data.node_types
)

print(
    "Edge types:",
    data.edge_types
)


# ============================================================
# 2. Print Original Node Counts
# ============================================================

print("\nOriginal Node Counts")
print("-" * 70)

for node_type in data.node_types:

    num_nodes = data[
        node_type
    ].num_nodes

    feature_dim = data[
        node_type
    ].x.shape[1]

    print(
        f"{node_type:12s} "
        f"nodes = {num_nodes:6d} "
        f"features = {feature_dim:4d}"
    )


# ============================================================
# 3. Print Original Edge Counts
# ============================================================

print("\nOriginal Edge Counts")
print("-" * 70)

for edge_type in data.edge_types:

    num_edges = data[
        edge_type
    ].edge_index.shape[1]

    print(
        f"{str(edge_type):60s} "
        f"edges = {num_edges:8d}"
    )


# ============================================================
# 4. Create Sampler
# ============================================================

print("\n" + "=" * 70)
print("STEP 2: Creating CLA-HG Hybrid Sampler")
print("=" * 70)

sampler = CLAHGHybridSampler(

    data,

    first_hop=FIRST_HOP,

    second_hop=SECOND_HOP,

    restart_prob=RESTART_PROB,

    walk_length=WALK_LENGTH,

    walks_per_root=WALKS_PER_ROOT,

    seed=SEED,
)


print("\nSampler Configuration")
print("-" * 70)

print(
    f"First hop neighbors  : {FIRST_HOP}"
)

print(
    f"Second hop neighbors : {SECOND_HOP}"
)

print(
    f"Restart probability  : {RESTART_PROB}"
)

print(
    f"Walk length          : {WALK_LENGTH}"
)

print(
    f"Walks per root       : {WALKS_PER_ROOT}"
)


# ============================================================
# 5. Print Meta-path Definitions
# ============================================================

print("\nMeta-paths")
print("-" * 70)

for i, meta_path in enumerate(
    sampler.meta_paths
):

    print(
        f"P{i + 1}:"
    )

    print(
        f"    {meta_path[0]}"
    )

    print(
        f"    {meta_path[1]}"
    )


# ============================================================
# 6. Select Root Repositories
# ============================================================

print("\n" + "=" * 70)
print("STEP 3: Selecting Root Repositories")
print("=" * 70)


num_repositories = (
    data["repo"].num_nodes
)


if num_repositories < NUM_ROOTS:

    root_repos = list(
        range(
            num_repositories
        )
    )

else:

    root_repos = list(
        range(
            NUM_ROOTS
        )
    )


print(
    "Root repositories:",
    root_repos
)


# ============================================================
# 7. Test Meta-path Random Walk
# ============================================================

print("\n" + "=" * 70)
print("STEP 4: Testing Meta-path Random Walk")
print("=" * 70)


for root_repo in root_repos:

    print(
        f"\nRoot Repository: {root_repo}"
    )

    print(
        "-" * 50
    )

    for meta_path_id, meta_path in enumerate(
        sampler.meta_paths
    ):

        neighbors = (
            sampler.meta_path_random_walk(
                root_repo,
                meta_path_id,
            )
        )

        print(
            f"\nMeta-path P{meta_path_id + 1}"
        )

        print(
            f"  Definition:"
        )

        print(
            f"    {meta_path[0]}"
        )

        print(
            f"    {meta_path[1]}"
        )

        print(
            f"  Neighbors found: "
            f"{len(neighbors)}"
        )

        print(
            f"  Sample:"
            f" {list(neighbors)[:20]}"
        )


# ============================================================
# 8. Test Combined Meta-path Neighbors
# ============================================================

print("\n" + "=" * 70)
print("STEP 5: Testing Combined Meta-path Neighbors")
print("=" * 70)


for root_repo in root_repos:

    neighbors = (
        sampler.get_meta_path_neighbors(
            root_repo
        )
    )

    print(
        f"\nRoot Repo {root_repo}"
    )

    print(
        f"Total meta-path neighbors: "
        f"{len(neighbors)}"
    )

    print(
        "Neighbors:",
        list(neighbors)[:30]
    )


# ============================================================
# 9. Test First-hop Sampling
# ============================================================

print("\n" + "=" * 70)
print("STEP 6: Testing First-hop Sampling")
print("=" * 70)


all_first_hop = {}


for root_repo in root_repos:

    hop1 = sampler.sample_first_hop(
        root_repo
    )

    all_first_hop[
        root_repo
    ] = hop1

    print(
        f"\nRoot Repo {root_repo}"
    )

    print(
        f"First-hop neighbors: "
        f"{len(hop1)}"
    )

    print(
        "Neighbors:",
        hop1
    )

    if len(hop1) <= FIRST_HOP:

        print(
            "Status: OK "
            "(within sampling limit)"
        )

    else:

        print(
            "ERROR: "
            "Exceeded first-hop limit!"
        )


# ============================================================
# 10. Test Second-hop Sampling
# ============================================================

print("\n" + "=" * 70)
print("STEP 7: Testing Second-hop Sampling")
print("=" * 70)


all_second_hop = {}


for root_repo in root_repos:

    hop1 = all_first_hop[
        root_repo
    ]

    already_selected = set(

        [
            root_repo
        ]

        + hop1
    )

    print(
        f"\nRoot Repo {root_repo}"
    )

    for hop1_repo in hop1:

        hop2 = (
            sampler.sample_second_hop(
                hop1_repo,
                already_selected,
            )
        )

        all_second_hop[
            hop1_repo
        ] = hop2

        print(
            f"\n  1-hop Repo: "
            f"{hop1_repo}"
        )

        print(
            f"  2-hop neighbors: "
            f"{len(hop2)}"
        )

        print(
            f"  Neighbors: "
            f"{hop2}"
        )

        if len(hop2) <= SECOND_HOP:

            print(
                "  Status: OK"
            )

        else:

            print(
                "  ERROR: "
                "Exceeded second-hop limit!"
            )


# ============================================================
# 11. Build Final Sampled Subgraph
# ============================================================

print("\n" + "=" * 70)
print("STEP 8: Building Sampled Heterogeneous Subgraph")
print("=" * 70)


subgraph = sampler.sample_batch(
    root_repos
)


# ============================================================
# 12. Print Sampled Node Counts
# ============================================================

print("\nSampled Node Counts")
print("-" * 70)


for node_type in subgraph.node_types:

    num_nodes = (
        subgraph[
            node_type
        ].num_nodes
    )

    feature_dim = (
        subgraph[
            node_type
        ].x.shape[1]
    )

    print(

        f"{node_type:12s} "

        f"nodes = {num_nodes:6d} "

        f"features = {feature_dim:4d}"
    )


# ============================================================
# 13. Print Sampled Edge Counts
# ============================================================

print("\nSampled Edge Counts")
print("-" * 70)


for edge_type in subgraph.edge_types:

    num_edges = (
        subgraph[
            edge_type
        ].edge_index.shape[1]
    )

    print(

        f"{str(edge_type):60s} "

        f"edges = {num_edges:8d}"
    )


# ============================================================
# 14. Print Root Repositories
# ============================================================

print("\nRoot Repository IDs in Subgraph")
print("-" * 70)


print(
    subgraph.root_repos.tolist()
)


# ============================================================
# 15. Validate Edge Indices
# ============================================================

print("\n" + "=" * 70)
print("STEP 9: Validating Sampled Graph")
print("=" * 70)


validation_passed = True


for edge_type in subgraph.edge_types:

    src_type, relation, dst_type = (
        edge_type
    )

    edge_index = (
        subgraph[
            edge_type
        ].edge_index
    )


    src_count = (
        subgraph[
            src_type
        ].num_nodes
    )

    dst_count = (
        subgraph[
            dst_type
        ].num_nodes
    )


    # --------------------------------------------------------
    # Check source indices
    # --------------------------------------------------------

    if edge_index.numel() > 0:

        max_src = (
            edge_index[0].max().item()
        )

        max_dst = (
            edge_index[1].max().item()
        )


        if max_src >= src_count:

            print(
                f"ERROR: Invalid source index "
                f"in {edge_type}"
            )

            validation_passed = False


        if max_dst >= dst_count:

            print(
                f"ERROR: Invalid destination "
                f"index in {edge_type}"
            )

            validation_passed = False


# ============================================================
# 16. Final Result
# ============================================================

print("\n" + "=" * 70)
print("SAMPLER TEST RESULT")
print("=" * 70)


if validation_passed:

    print(
        "\nSUCCESS"
    )

    print(
        "All sampled edge indices are valid."
    )

    print(
        "The heterogeneous subgraph was "
        "created successfully."
    )

else:

    print(
        "\nFAILED"
    )

    print(
        "There are invalid edge indices."
    )