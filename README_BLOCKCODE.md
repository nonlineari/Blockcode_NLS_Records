# NNLR Music NFT Database (Blockcode Edition)

A database system for managing local music files and their corresponding NFT metadata using **4D blockcode addressing** on tesseract geometry instead of traditional blockchain cryptography.

## Overview

This blockcode rewrite provides:
- **Tesseract-based addressing**: NFTs located at 4D vertices instead of hash addresses
- **Blockcode transformations**: Quote/unquote operations replace cryptographic signatures
- **4D ownership tracking**: Spatial + temporal coordinates for NFT location
- **Pattern-based identification**: Code sequences (AB, AABB, P&B, Fold) replace token IDs
- **Viral RNA mutations**: Temporal propagation of NFT metadata through T-edges

## Key Differences from Traditional NFT Systems

| Traditional NFT | Blockcode NFT |
|----------------|---------------|
| Hash address: `0x7f3d9a2b...` | Blockcode address: `[AB.2:4.P&B.F1] + [0,0,0,0]` |
| Token ID: `12345` | Pattern code: `AB.AABB.F2` |
| Crypto signature | Quote/unquote transformation |
| Blockchain transaction | Tesseract edge traversal |
| Gas fees in AVAX | Path distance in 4D |
| Public/private keys | 4D vector alignment |

## Architecture

```
Blockcode NFT System
  │
  ├─ 16 Tesseract Vertices (4D space)
  │    Each vertex = potential NFT location
  │    Coordinates: (x,y,z,t) ∈ {0,1}⁴
  │
  ├─ 32 Tesseract Edges (communication paths)
  │    X-edges: AB pattern
  │    Y-edges: AABB pattern
  │    Z-edges: P&B pattern
  │    T-edges: Fold operations
  │
  ├─ NFT Metadata
  │    Traditional: JSON on IPFS
  │    Blockcode: Pattern sequence + 4D vector
  │
  └─ Ownership Transfer
       Traditional: Blockchain transaction
       Blockcode: Tesseract path traversal
```

## NFT Blockcode Format

```python
# Traditional NFT
nft = {
    "token_id": 12345,
    "owner": "0x7f3d9a2b...",
    "metadata_uri": "ipfs://Qm..."
}

# Blockcode NFT
nft = {
    "pattern_code": "AB.AABB.P&B.F1",
    "vertex": [0, 0, 0, 0],  # Tesseract position
    "owner_pattern": "AABB.3:3.P|B.F2",
    "metadata_vector": [0.5, 0.3, 0.8, 1.2]  # 4D metadata encoding
}
```

## Core Components

### 1. BlockcodeNFTClient
Replaces `ExperimentalAvalancheNFT` with tesseract-based operations:

```python
from blockcode_nft_client import BlockcodeNFTClient

client = BlockcodeNFTClient(tesseract_id="main")

# Mint NFT at tesseract vertex
nft = client.mint_nft(
    pattern_code="AB.AABB.F1",
    vertex=[0, 0, 0, 0],
    owner_pattern="AABB.3:3.F2",
    metadata={
        "title": "Rave Track #1",
        "audio_vector": [0.5, 0.3, 0.8, 1.2]
    }
)

# Transfer NFT to different vertex
transfer = client.transfer_nft(
    pattern_code="AB.AABB.F1",
    from_vertex=[0, 0, 0, 0],
    to_vertex=[1, 0, 0, 0],
    owner_pattern="ABBA.2:4.F3"
)
```

### 2. TesseractProtocolFactory
Replaces `ProtocolFactory` with tesseract-specific routing:

```python
from tesseract_protocol_factory import TesseractProtocolFactory

# Create tesseract network
factory = TesseractProtocolFactory()
client = factory.create_client(
    protocol="tesseract",
    network="main",
    local_vertex=[0, 0, 0, 0]
)
```

### 3. BlockcodeDatabase
Extended database schema for blockcode NFTs:

```sql
-- Traditional: nft_records table
CREATE TABLE nft_records (
    token_id INTEGER PRIMARY KEY,
    owner_address TEXT,
    metadata_uri TEXT
);

-- Blockcode: blockcode_nft_records table
CREATE TABLE blockcode_nft_records (
    pattern_code TEXT PRIMARY KEY,
    vertex_x INTEGER,
    vertex_y INTEGER,
    vertex_z INTEGER,
    vertex_t INTEGER,
    owner_pattern TEXT,
    metadata_vector_0 REAL,
    metadata_vector_1 REAL,
    metadata_vector_2 REAL,
    metadata_vector_3 REAL,
    created_at TIMESTAMP,
    UNIQUE(vertex_x, vertex_y, vertex_z, vertex_t)
);
```

## Usage Examples

### Mint a Music NFT with Blockcode

```python
from blockcode_nft_client import BlockcodeNFTClient

# Initialize client at tesseract origin
client = BlockcodeNFTClient(local_vertex=[0, 0, 0, 0])

# Mint music NFT
music_nft = client.mint_nft(
    pattern_code="AB.2:4.P&B.F1",  # Unique pattern
    vertex=[0, 0, 0, 0],            # Mint at origin
    owner_pattern="AABB.3:3.P|B.F2",  # Owner's blockcode
    metadata={
        "title": "Naked Nuras Loves Rave - Track 001",
        "artist": "NNLR",
        "duration": 245.3,
        "bpm": 140,
        "audio_vector": [0.7, 0.2, 0.9, 1.5]  # 4D audio fingerprint
    }
)

print(f"NFT minted at vertex {music_nft['vertex']}")
print(f"Pattern: {music_nft['pattern_code']}")
```

### Transfer NFT Across Tesseract

```python
# Transfer from vertex (0,0,0,0) to (1,0,0,0) via X-edge
transfer = client.transfer_nft(
    pattern_code="AB.2:4.P&B.F1",
    from_vertex=[0, 0, 0, 0],
    to_vertex=[1, 0, 0, 0],
    new_owner_pattern="ABBA.4:4.P→B.F3"
)

# Calculate transformation
path = client.calculate_path([0,0,0,0], [1,0,0,0])
# Returns: ['X-edge'] with AB pattern transformation
```

### Query NFT by Pattern

```python
# Find NFT by pattern code
nft = client.get_nft_by_pattern("AB.2:4.P&B.F1")
print(f"Located at vertex: {nft['vertex']}")
print(f"Owner pattern: {nft['owner_pattern']}")

# Find all NFTs at a vertex
nfts_at_origin = client.get_nfts_at_vertex([0, 0, 0, 0])
```

### Propagate NFT Through Time

```python
# Move NFT through temporal T-edge (time evolution)
evolved_nft = client.propagate_temporal(
    pattern_code="AB.2:4.P&B.F1",
    from_vertex=[0, 0, 0, 0],  # t=0
    to_vertex=[0, 0, 0, 1],    # t=1
    fold_operation="F1"
)

# Creates "mutation" via viral RNA mechanism
```

## Installation

```bash
cd ~/blockcode
pip install -r requirements_blockcode.txt
python setup_blockcode_db.py
```

## Simulators

Two interactive simulators are available for testing and visualization:

### 1. CLI Simulator
Terminal-based with ASCII visualization:
```bash
# Interactive mode
python blockcode_simulator.py

# Demo mode
python blockcode_simulator.py --demo

# Auto mode (10 steps)
python blockcode_simulator.py --auto
```

### 2. Web Simulator
Browser-based with graphics:
```bash
open web_simulator.html
# Or open in any modern browser
```

See `SIMULATOR_README.md` for complete documentation.

## Advantages of Blockcode NFTs

1. **No Gas Fees**: Path distance replaces transaction fees
2. **Geometric Security**: Tesseract topology constrains valid operations
3. **4D Metadata**: Richer encoding than flat JSON
4. **Temporal Tracking**: Built-in time dimension for provenance
5. **Pattern Uniqueness**: Code sequences replace numeric IDs
6. **Viral Evolution**: Mutations through T-edges create dynamic metadata

## Migration from Traditional NFTs

To convert existing Avalanche NFTs to blockcode format:

```python
from blockcode_migration import migrate_avalanche_to_blockcode

# Convert traditional NFT
traditional_nft = {
    "token_id": 12345,
    "owner": "0x7f3d9a2b...",
    "metadata_uri": "ipfs://Qm..."
}

blockcode_nft = migrate_avalanche_to_blockcode(traditional_nft)
# Returns blockcode format with pattern + vertex
```

## Files Structure

```
blockcode_nft_rewrite/
├── README_BLOCKCODE.md              # This file
├── blockcode_nft_client.py          # Main client (replaces avalanche)
├── tesseract_protocol_factory.py   # Protocol factory for tesseract
├── blockcode_database.py            # Database with blockcode schema
├── blockcode_schema.sql             # SQL schema for blockcodes
├── examples/
│   ├── mint_blockcode_nft.py        # Example minting
│   ├── transfer_blockcode_nft.py    # Example transfer
│   └── query_blockcode_nft.py       # Example queries
├── migration/
│   └── avalanche_to_blockcode.py    # Migration tool
└── tests/
    └── test_blockcode_nft.py        # Unit tests
```

## Network Services Integration

### Temporal Evolution via Network Events

NFTs can **automatically evolve** based on real-world network connectivity:

```python
from network_nft_bridge import create_network_nft_bridge

# Create bridge
bridge = create_network_nft_bridge()

# NFT evolves when WiFi connects
evolved = bridge.evolve_nft_on_wifi_change(
    pattern_code="AB.2:4.P&B.F1",
    wifi_event="connect"  # or "disconnect"
)
# NFT moves through T-edge: [x,y,z,0] → [x,y,z,1]
```

### Network → Tesseract Mapping

```
Network State          →  Tesseract Vertex
─────────────────────     ─────────────────
WiFi connected         →  x = 1
Ethernet active        →  y = 1
VPN active             →  z = 1
Event occurred         →  t = 1

Example:
  WiFi + Ethernet + No VPN + Event → [1, 1, 0, 1]
```

### Supported Network Events

| Event | Evolution | Edge Type |
|-------|-----------|-----------|
| WiFi connect/disconnect | Temporal propagation | T-edge (Fold) |
| Network scan complete | Spatial shift | X-edge (AB) |
| Peer discovered | Spatial shift | Y-edge (AABB) |
| VPN connect | Spatial shift | Z-edge (P&B) |
| Bandwidth change | Metadata update | None |
| Latency spike | Temporal propagation | T-edge (Fold F3) |

See `NETWORK_INTEGRATION.md` for complete documentation.

## Next Steps

1. ✅ Implement `blockcode_nft_client.py` with tesseract operations
2. ✅ Create `tesseract_protocol_factory.py` for routing
3. ✅ Add network services integration
4. ⏳ Create `blockcode_schema.sql` for 4D NFT storage
5. ⏳ Add migration tools for existing NFTs
6. ⏳ Write tests for blockcode transformations
7. ⏳ Build web dashboard for visualization

## License

Same as original: Dual-licensed under MIT OR GPL-3.0-or-later
