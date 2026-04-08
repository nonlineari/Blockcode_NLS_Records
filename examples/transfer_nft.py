"""Example: Transfer a blockcode NFT across tesseract vertices."""

import sys
sys.path.insert(0, '..')

from blockcode_nft_client import get_blockcode_nft_client


def main():
    """Transfer an NFT across tesseract vertices."""
    
    # Initialize client
    client = get_blockcode_nft_client(
        tesseract_id="nnlr-main",
        local_vertex=[0, 0, 0, 0]
    )
    
    print("\n" + "="*60)
    print("Transferring Blockcode NFT on Tesseract")
    print("="*60 + "\n")
    
    # First, mint an NFT
    print("Step 1: Minting NFT at origin...")
    nft = client.mint_nft(
        pattern_code="ABBA.4:4.P_B.F3",
        vertex=[0, 0, 0, 0],
        owner_pattern="AB.2:4.P_B.F1",
        metadata={
            "title": "Rave Track 2",
            "audio_vector": [0.5, 0.8, 0.3, 1.2]
        }
    )
    print(f"NFT minted at {nft['vertex']}")
    
    # Transfer along X-edge
    print("\nStep 2: Transferring along X-edge...")
    
    transfer1 = client.transfer_nft(
        pattern_code="ABBA.4:4.P_B.F3",
        from_vertex=[0, 0, 0, 0],
        to_vertex=[1, 0, 0, 0],
        new_owner_pattern="AABB.3:3.P_B.F2"
    )
    
    print(f"Transfer complete")
    print(f"  Distance: {transfer1['distance']} hops")
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
