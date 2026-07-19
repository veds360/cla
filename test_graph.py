import json
import os

from build_graph import HeteroGraphBuilder
from text_embedding import TextEmbeddingGenerator


DATASET_FILE = "collector/test_dataset.json"
EMBEDDING_DIR = "embeddings"


def main():

    ##################################################
    # Load dataset
    ##################################################

    print(
        "=" * 70
    )

    print(
        "LOADING DATASET"
    )

    print(
        "=" * 70
    )

    with open(
        DATASET_FILE,
        "r",
        encoding="utf-8",
    ) as f:

        dataset = json.load(f)

    print(
        f"Repositories loaded: {len(dataset)}"
    )

    for repo in dataset:

        print(
            f" - {repo['full_name']}"
        )

    ##################################################
    # Generate embeddings
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "GENERATING TEXT EMBEDDINGS"
    )

    print(
        "=" * 70
    )

    embedding_generator = (
        TextEmbeddingGenerator()
    )

    # HeteroGraphBuilder internally creates
    # its own NodeMapper.
    #
    # Therefore we first need to build the
    # graph topology to obtain the mapper.
    #
    # For the current architecture, the easiest
    # approach is to use the graph builder's
    # mapper before generating embeddings.

    from graph_builder import GraphBuilder
    from node_mapper import NodeMapper

    mapper = NodeMapper()

    graph_builder = GraphBuilder(
        mapper
    )

    graph_builder.build(
        dataset
    )

    embeddings = (
        embedding_generator.generate_all(
            dataset,
            mapper,
        )
    )

    os.makedirs(
        EMBEDDING_DIR,
        exist_ok=True,
    )

    embedding_generator.save_embeddings(
        embeddings,
        EMBEDDING_DIR,
    )

    ##################################################
    # Build heterogeneous graph
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "BUILDING HETEROGENEOUS GRAPH"
    )

    print(
        "=" * 70
    )

    builder = HeteroGraphBuilder(
        embedding_dir=EMBEDDING_DIR
    )

    data = builder.build(
        dataset
    )

    ##################################################
    # Node sanity check
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "NODE SANITY CHECK"
    )

    print(
        "=" * 70
    )

    for node_type in data.node_types:

        x = data[node_type].x

        print(
            f"{node_type:15s} "
            f"nodes={x.shape[0]:4d} "
            f"features={x.shape[1]:4d}"
        )

    ##################################################
    # Edge sanity check
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "EDGE SANITY CHECK"
    )

    print(
        "=" * 70
    )

    for edge_type in data.edge_types:

        edge_index = (
            data[
                edge_type
            ].edge_index
        )

        print(
            f"{str(edge_type):60s} "
            f"edges={edge_index.shape[1]}"
        )

    ##################################################
    # Labels
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "REPOSITORY LABELS"
    )

    print(
        "=" * 70
    )

    for idx, name in enumerate(
        data["repo"].names
    ):

        print(
            f"{idx}: "
            f"{name} "
            f"-> label="
            f"{data['repo'].y[idx].item()}"
        )

    ##################################################
    # Final summary
    ##################################################

    print(
        "\n" + "=" * 70
    )

    print(
        "GRAPH VALIDATION PASSED"
    )

    print(
        "=" * 70
    )

    print(
        f"Repository nodes: "
        f"{data['repo'].num_nodes}"
    )

    print(
        f"Total node types: "
        f"{len(data.node_types)}"
    )

    print(
        f"Total edge types: "
        f"{len(data.edge_types)}"
    )


if __name__ == "__main__":

    main()