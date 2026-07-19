# hetero_gat.py

import torch
import torch.nn as nn

from torch_geometric.nn import HeteroConv, GATConv


class HeteroGATLayer(nn.Module):
    """
    One heterogeneous Graph Attention layer.

    Each edge relation gets its own GATConv.

    Example relations:

        repo -> package
        package -> repo

        repo -> user
        user -> repo

        repo -> filetype
        filetype -> repo

        repo -> security
        security -> repo

        repo -> activity
        activity -> repo

        repo -> community
        community -> repo

        repo -> popularity
        popularity -> repo
    """

    def __init__(
        self,
        metadata,
        hidden_dim=128,
        heads=4,
        dropout=0.2,
    ):

        super().__init__()

        self.hidden_dim = hidden_dim
        self.heads = heads

        # --------------------------------------------------
        # GAT convolution for every edge relation
        # --------------------------------------------------

        self.conv = HeteroConv(

            {

                edge_type: GATConv(

                    (
                        hidden_dim,
                        hidden_dim,
                    ),

                    hidden_dim,

                    heads=heads,

                    concat=False,

                    dropout=dropout,

                    add_self_loops=False,

                )

                for edge_type in metadata[1]

            },

            aggr="sum",

        )

        # --------------------------------------------------
        # Normalization per node type
        # --------------------------------------------------

        self.norms = nn.ModuleDict(

            {

                node_type:
                nn.LayerNorm(
                    hidden_dim
                )

                for node_type in metadata[0]

            }

        )

        # --------------------------------------------------
        # Dropout
        # --------------------------------------------------

        self.dropout = nn.Dropout(
            dropout
        )

    # ======================================================
    # Forward
    # ======================================================

    def forward(
        self,
        x_dict,
        edge_index_dict,
    ):

        # --------------------------------------------------
        # Graph Attention message passing
        # --------------------------------------------------

        out_dict = self.conv(

            x_dict,

            edge_index_dict,

        )

        # --------------------------------------------------
        # Activation + residual connection
        # --------------------------------------------------

        final_dict = {}

        for node_type in x_dict:

            # --------------------------------------------------
            # Some node types may not receive messages in a
            # sampled subgraph.
            #
            # In that case, preserve their original embedding.
            # --------------------------------------------------

            if node_type in out_dict:

                out = out_dict[
                    node_type
                ]

                # Residual connection

                out = out + x_dict[
                    node_type
                ]

                # Layer normalization

                out = self.norms[
                    node_type
                ](
                    out
                )

                # Activation

                out = torch.relu(
                    out
                )

                # Dropout

                out = self.dropout(
                    out
                )

                final_dict[
                    node_type
                ] = out

            else:

                final_dict[
                    node_type
                ] = x_dict[
                    node_type
                ]

        return final_dict


# ==========================================================
# Two-Layer Heterogeneous Graph Attention Network
# ==========================================================

class HeteroGAT(nn.Module):

    """
    Two-layer heterogeneous Graph Attention Network.

    Pipeline:

        InputEncoder
             |
             v
        HeteroGAT Layer 1
             |
             v
        HeteroGAT Layer 2
             |
             v
        Final node embeddings

    Every node type is mapped to:

        hidden_dim = 128
    """

    def __init__(
        self,
        metadata,
        hidden_dim=128,
        heads=4,
        dropout=0.2,
    ):

        super().__init__()

        self.hidden_dim = (
            hidden_dim
        )

        # --------------------------------------------------
        # First GAT layer
        # --------------------------------------------------

        self.gat1 = HeteroGATLayer(

            metadata=metadata,

            hidden_dim=hidden_dim,

            heads=heads,

            dropout=dropout,

        )

        # --------------------------------------------------
        # Second GAT layer
        # --------------------------------------------------

        self.gat2 = HeteroGATLayer(

            metadata=metadata,

            hidden_dim=hidden_dim,

            heads=heads,

            dropout=dropout,

        )

    # ======================================================
    # Forward
    # ======================================================

    def forward(
        self,
        x_dict,
        edge_index_dict,
    ):

        # ==================================================
        # GAT Layer 1
        # ==================================================

        x_dict = self.gat1(

            x_dict,

            edge_index_dict,

        )

        # ==================================================
        # GAT Layer 2
        # ==================================================

        x_dict = self.gat2(

            x_dict,

            edge_index_dict,

        )

        return x_dict


# ==========================================================
# Complete Input Encoder + Heterogeneous GAT
# ==========================================================

class CLAHGEncoder(nn.Module):

    """
    Complete encoder:

        Raw node features
              |
              v
        InputEncoder
              |
              v
        128-d initial embeddings
              |
              v
        Heterogeneous GAT Layer 1
              |
              v
        Heterogeneous GAT Layer 2
              |
              v
        Final 128-d node embeddings
    """

    def __init__(
        self,
        metadata,
        hidden_dim=128,
        text_embedding_dim=384,
        heads=4,
        dropout=0.2,
    ):

        super().__init__()

        # --------------------------------------------------
        # Input feature encoder
        # --------------------------------------------------

        from input_encoder import (
            InputEncoder
        )

        self.input_encoder = (
            InputEncoder(

                hidden_dim=hidden_dim,

                text_embedding_dim=(
                    text_embedding_dim
                ),

                dropout=dropout,

            )
        )

        # --------------------------------------------------
        # Heterogeneous GAT
        # --------------------------------------------------

        self.gat = HeteroGAT(

            metadata=metadata,

            hidden_dim=hidden_dim,

            heads=heads,

            dropout=dropout,

        )

    # ======================================================
    # Forward
    # ======================================================

    def forward(
        self,
        data,
    ):

        # ==================================================
        # Step 1: Encode raw node features
        # ==================================================

        x_dict = self.input_encoder(
            data
        )

        # ==================================================
        # Step 2: Graph Attention
        # ==================================================

        x_dict = self.gat(

            x_dict,

            data.edge_index_dict,

        )

        return x_dict


# ==========================================================
# Test
# ==========================================================

if __name__ == "__main__":

    # ------------------------------------------------------
    # Load graph
    # ------------------------------------------------------

    data = torch.load(

        "graph.pt",

        map_location="cpu",

        weights_only=False,

    )

    # ------------------------------------------------------
    # Get metadata
    # ------------------------------------------------------

    metadata = data.metadata()

    print(
        "\nGraph Metadata"
    )

    print(
        "=============="
    )

    print(
        "Node types:",
        metadata[0]
    )

    print(
        "\nEdge types:"
    )

    for edge_type in metadata[1]:

        print(
            edge_type
        )

    # ------------------------------------------------------
    # Create model
    # ------------------------------------------------------

    model = CLAHGEncoder(

        metadata=metadata,

        hidden_dim=128,

        text_embedding_dim=384,

        heads=4,

        dropout=0.2,

    )

    # ------------------------------------------------------
    # Forward pass
    # ------------------------------------------------------

    model.eval()

    with torch.no_grad():

        embeddings = model(
            data
        )

    # ------------------------------------------------------
    # Print output
    # ------------------------------------------------------

    print(
        "\nOutput Embeddings"
    )

    print(
        "================="
    )

    for (
        node_type,
        embedding,
    ) in embeddings.items():

        print(

            f"{node_type:12s} -> "

            f"{tuple(embedding.shape)}"

        )