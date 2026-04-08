"""Example: Mint a blockcode NFT on tesseract."""

import sys
sys.path.insert(0, '..')

from blockcode_nft_client import get_blockcode_nft_client


def main():
    """Mint a music NFT using blockcode addressing."""
    
    # Initialize client at tesseract origin
    client = get_blockcode_nft_client(
        tesseract_id="nnlr-main",
        local_vertex=[0, 0, 0, 0]
    )
    
    print("\n" + "="*60)
    print("Minting NNLR Music NFT with Blockcode")
    print("="*60 + "\n")
    
    # Define NFT metadata
    metadata = {
        "title": "Naked Nuras Loves Rave - Track 001",
        "artist": "NNLR",
        "album": "Tesseract Sessions",
        "duration": 245.3,
        "bpm": 140,
        "key": "Am",
        "audio_vector": [0.7, 0.2, 0.9, 1.5],  # 4D audio fingerprint
        "description": "First track from the tesseract collection"
    }
    
    # Mint NFT
    nft = client.mint_nft(
        pattern_code="AB.2:4.P&B.F1",      # Unique blockcode pattern
        vertex=[0, 0, 0, 0],                # Mint at tesseract origin
        owner_pattern="AABB.3:3.P|B.F2",    # Owner's blockcode
        metadata=metadata
    )
    
    print("\n" + "-"*60)
    print("NFT Minted Successfully!")
    print("-"*60)
    print(f"Pattern Code: {nft['pattern_code']}")
    print(f"Vertex: {nft['vertex']}")
    print(f"Owner Pattern: {nft['owner_pattern']}")
    print(f"Title: {nft['metadata']['title']}")
    print(f"Audio Vector: {nft['metadata']['audio_vector']}")
    print(f"Created: {nft['created_at']}")
    
    # Verify NFT
    print("\n" + "-"*60)
    print("Verifying NFT...")
    print("-"*60)
    
    retrieved = client.get_nft_by_pattern("AB.2:4.P&B.F1")
    if retrieved:
        print(f"✓ NFT verified at vertex {retrieved['vertex']}")
    else:
        print("✗ NFT not found")
    
    # Get tesseract stats
    print("\n" + "-"*60)
    print("Tesseract Statistics")
    print("-"*60)
    
    stats = client.get_tesseract_stats()
    print(f"Total NFTs: {stats['total_nfts']}")
    print(f"Occupied Vertices: {stats['occupied_vertices']}/{stats['max_vertices']}")
    print(f"Distribution: {stats['distribution']}")
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
