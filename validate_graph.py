# validate_graph.py

def validate_graph(data):

    print("=" * 60)

    print("NODE TYPES")

    for node_type in data.node_types:

        print(
            f"{node_type:15s}",
            data[node_type].num_nodes,
        )

    print()

    print("EDGE TYPES")

    for edge in data.edge_types:

        print(
            f"{edge}",
            data[edge].edge_index.size(1),
        )

    print()

    print("METADATA")

    print(data.metadata())

    print("=" * 60)