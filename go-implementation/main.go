package main

import (
	"context"
	"fmt"
	"log"
	"time"
)

func main() {
	fmt.Println("================================================================================")
	fmt.Println("                    Blockcode NFT System (GO Implementation)")
	fmt.Println("================================================================================\n")

	// Initialize service
	service := NewBlockcodeService()
	ctx := context.Background()

	fmt.Println("✓ Blockcode service initialized")
	fmt.Println("✓ Lingo parser ready")
	fmt.Println("✓ Tesseract geometry loaded (16 vertices, 32 edges)")
	fmt.Println("✓ GO channels active for event streaming\n")

	// Demo: Mint NFTs
	fmt.Println("Demo 1: Minting NFTs")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	nft1, err := service.MintNFT(
		ctx,
		"AB.2:4.P&B.F1",
		Vertex{0, 0, 0, 0},
		"NNLR.MAIN.F0",
		map[string]any{
			"title":        "Rave Track #1",
			"artist":       "NNLR",
			"bpm":          140,
			"audio_vector": []float64{0.7, 0.2, 0.9, 1.5},
		},
	)

	if err != nil {
		log.Fatalf("Mint failed: %v", err)
	}

	fmt.Printf("✓ NFT minted: %s\n", nft1.PatternCode)
	fmt.Printf("  Vertex: %v\n", nft1.Vertex)
	fmt.Printf("  Owner: %s\n\n", nft1.OwnerPattern)

	nft2, _ := service.MintNFT(
		ctx,
		"AABB.3:3.P|B.F2",
		Vertex{1, 0, 0, 0},
		"NNLR.SECONDARY.F0",
		map[string]any{
			"title":  "Rave Track #2",
			"artist": "NNLR",
		},
	)

	fmt.Printf("✓ NFT minted: %s\n", nft2.PatternCode)
	fmt.Printf("  Vertex: %v\n\n", nft2.Vertex)

	// Demo: Transfer NFT
	fmt.Println("Demo 2: Transferring NFT")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	transfer, err := service.TransferNFT(
		ctx,
		"AB.2:4.P&B.F1",
		Vertex{0, 0, 0, 0},
		Vertex{1, 0, 0, 0},
		"NNLR.MAIN.F0",
	)

	if err != nil {
		log.Fatalf("Transfer failed: %v", err)
	}

	fmt.Printf("✓ Transfer complete\n")
	fmt.Printf("  From: %v\n", transfer.FromVertex)
	fmt.Printf("  To:   %v\n", transfer.ToVertex)
	fmt.Printf("  Path: %v\n", transfer.Path)
	fmt.Printf("  Distance: %d hops\n\n", transfer.Distance)

	// Demo: Temporal Evolution
	fmt.Println("Demo 3: Temporal Evolution (T-edge)")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	evolved, err := service.PropagateTemporalNFT(
		ctx,
		"AABB.3:3.P|B.F2",
		"F3",
	)

	if err != nil {
		log.Fatalf("Evolution failed: %v", err)
	}

	fmt.Printf("✓ NFT evolved via T-edge\n")
			fmt.Printf("  Original: %s at %v\n", "AABB.3:3.P|B.F2", Vertex{1, 0, 0, 0})
	fmt.Printf("  Evolved:  %s at %v\n", evolved.PatternCode, evolved.Vertex)
	fmt.Printf("  Fold applied: F3\n\n")

	// Demo: Query NFTs
	fmt.Println("Demo 4: Querying NFTs")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	allNFTs := service.ListAllNFTs()
	fmt.Printf("Total NFTs: %d\n\n", len(allNFTs))

	for _, nft := range allNFTs {
		fmt.Printf("• %s\n", nft.PatternCode)
		fmt.Printf("  Vertex: %v\n", nft.Vertex)
		fmt.Printf("  Owner: %s\n", nft.OwnerPattern)
		fmt.Printf("  Transfers: %d\n\n", len(nft.TransferHistory))
	}

	// Demo: Statistics
	fmt.Println("Demo 5: Tesseract Statistics")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	stats := service.GetTesseractStats()
	fmt.Printf("Total NFTs: %v\n", stats["total_nfts"])
	fmt.Printf("Occupied Vertices: %v/%v\n", stats["occupied_vertices"], stats["max_vertices"])
	fmt.Printf("Distribution: %v\n\n", stats["distribution"])

	// Demo: Event Streaming
	fmt.Println("Demo 6: GO Channel Event Streaming")
	fmt.Println("────────────────────────────────────────────────────────────────────────────────")

	// Subscribe to events
	go func() {
		eventStream := service.EventStream()
		timeout := time.After(2 * time.Second)
		
		for {
			select {
			case event := <-eventStream:
				fmt.Printf("[%s] Event: %s\n", 
					event.Timestamp.Format("15:04:05"), 
					event.Type)
			case <-timeout:
				return
			}
		}
	}()

	// Generate some events
	service.MintNFT(ctx, "AB.4:4.P→B.F4", Vertex{0, 1, 0, 0}, "TEST.F0", map[string]any{})
	time.Sleep(100 * time.Millisecond)
	service.TransferNFT(ctx, "AB.4:4.P→B.F4", Vertex{0, 1, 0, 0}, Vertex{0, 1, 1, 0}, "TEST.F0")
	
	time.Sleep(2 * time.Second)

	fmt.Println("\n================================================================================")
	fmt.Println("All demos complete! GO implementation working.")
	fmt.Println("================================================================================\n")
}
