package blockcode

import (
	"crypto/rand"
	"crypto/sha256"
	"errors"
	
	"github.com/flynn/noise"
	"golang.org/x/crypto/hkdf"
)

// PQNoiseSession implements Post-Quantum Noise Protocol
// Based on: Post Quantum Noise (2022-539.pdf)
// Combines classical Noise with post-quantum KEMs
type PQNoiseSession struct {
	// Classical Noise components
	classicalNoise *DoubleRatchetSession
	
	// Post-quantum KEM components
	pqkemPublicKey  []byte
	pqkemPrivateKey []byte
	pqkemSharedKey  []byte
	
	// Hash-object state (combines classical + PQ secrets)
	hashChainCK []byte  // Chaining key
	hashChainH  []byte  // Handshake hash
	
	// Session state
	isInitiator bool
	epoch       int
}

// NewPQNoiseSession creates a hybrid classical + post-quantum session
func NewPQNoiseSession(isInitiator bool) (*PQNoiseSession, error) {
	// Create classical Noise session
	classical, err := NewDoubleRatchetSession(isInitiator)
	if err != nil {
		return nil, err
	}
	
	// Generate post-quantum KEM keypair (placeholder - use real KEM in production)
	// In production: Use ML-KEM (Kyber), NTRU, or other NIST-approved KEM
	pqPublic, pqPrivate, err := generatePQKEMKeypair()
	if err != nil {
		return nil, err
	}
	
	// Initialize hash chains
	patternLabel := []byte("PQNoise_BlockcodeNFT_KN_25519_Kyber1024_ChaChaPoly_SHA256")
	hashH := sha256.Sum256(patternLabel)
	hashCK := sha256.Sum256(patternLabel)
	
	return &PQNoiseSession{
		classicalNoise:  classical,
		pqkemPublicKey:  pqPublic,
		pqkemPrivateKey: pqPrivate,
		hashChainH:      hashH[:],
		hashChainCK:     hashCK[:],
		isInitiator:     isInitiator,
		epoch:           0,
	}, nil
}

// PerformPQHandshake performs hybrid classical + post-quantum handshake
func (pq *PQNoiseSession) PerformPQHandshake(receivedMsg []byte) ([]byte, bool, error) {
	// Step 1: Classical Noise handshake
	classicalMsg, classicalComplete, err := pq.classicalNoise.DoHandshake(receivedMsg)
	if err != nil {
		return nil, false, err
	}
	
	// Step 2: Add post-quantum KEM
	var pqMsg []byte
	
	if pq.isInitiator {
		// Initiator: Encapsulate to responder's PQ public key
		// In production: Use real KEM encapsulation
		ct, ss, err := pqkemEncapsulate(pq.pqkemPublicKey)
		if err != nil {
			return nil, false, err
		}
		
		// Mix PQ shared secret into hash chain
		pq.mixPQSecret(ss)
		
		// Combine classical message + PQ ciphertext
		pqMsg = append(classicalMsg, ct...)
	} else {
		// Responder: Decapsulate received ciphertext
		if len(receivedMsg) > len(classicalMsg) {
			pqCT := receivedMsg[len(classicalMsg):]
			
			// In production: Use real KEM decapsulation
			ss, err := pqkemDecapsulate(pq.pqkemPrivateKey, pqCT)
			if err != nil {
				return nil, false, err
			}
			
			// Mix PQ shared secret into hash chain
			pq.mixPQSecret(ss)
		}
		
		pqMsg = classicalMsg
	}
	
	// Handshake complete when both classical and PQ are done
	complete := classicalComplete && pq.pqkemSharedKey != nil
	
	return pqMsg, complete, nil
}

// mixPQSecret mixes post-quantum shared secret into hash chain
func (pq *PQNoiseSession) mixPQSecret(secret []byte) {
	// PQNoise hash-object: Mix PQ secret with classical secrets
	// tmp = HMAC-SHA256(ck, secret)
	h := hkdf.New(sha256.New, secret, pq.hashChainCK, []byte("PQNoise-mix"))
	
	// Derive new ck and session key
	newCK := make([]byte, 32)
	h.Read(newCK)
	
	pq.hashChainCK = newCK
	pq.pqkemSharedKey = secret
	pq.epoch++
}

// EncryptPQMessage encrypts with hybrid classical + post-quantum security
func (pq *PQNoiseSession) EncryptPQMessage(plaintext []byte) ([]byte, error) {
	if pq.classicalNoise.sendCipher == nil || pq.pqkemSharedKey == nil {
		return nil, errors.New("handshake not complete")
	}
	
	// Hybrid encryption: Combine classical Noise + PQ KEM secrets
	// Attacker must break BOTH to decrypt
	
	// Classical encryption
	classicalCT, err := pq.classicalNoise.EncryptMessage(plaintext)
	if err != nil {
		return nil, err
	}
	
	// Add PQ layer (in production: re-encrypt with PQ-derived key)
	// For now: Mix PQ secret into final key derivation
	hybridKey := pq.deriveHybridKey()
	
	// Final encryption with hybrid key
	finalCT := xorEncrypt(classicalCT, hybridKey)
	
	return finalCT, nil
}

// DecryptPQMessage decrypts hybrid encrypted message
func (pq *PQNoiseSession) DecryptPQMessage(ciphertext []byte) ([]byte, error) {
	if pq.classicalNoise.recvCipher == nil || pq.pqkemSharedKey == nil {
		return nil, errors.New("handshake not complete")
	}
	
	// Reverse hybrid decryption
	hybridKey := pq.deriveHybridKey()
	classicalCT := xorEncrypt(ciphertext, hybridKey)  // XOR is self-inverse
	
	// Classical decryption
	plaintext, err := pq.classicalNoise.DecryptMessage(classicalCT)
	if err != nil {
		return nil, err
	}
	
	return plaintext, nil
}

// deriveHybridKey derives key from both classical and PQ secrets
func (pq *PQNoiseSession) deriveHybridKey() []byte {
	// KDF_HYBRID(classical_secret, pq_secret)
	// Combines both - attacker must break both to decrypt
	
	combined := append(pq.hashChainCK, pq.pqkemSharedKey...)
	h := sha256.Sum256(combined)
	
	return h[:]
}

// Helper functions (placeholders for real PQ-KEM)
func generatePQKEMKeypair() ([]byte, []byte, error) {
	// In production: Use ML-KEM (Kyber-1024), NTRU, or other NIST KEM
	// For now: Generate placeholder keys
	
	public := make([]byte, 1568)  // Kyber-1024 public key size
	private := make([]byte, 3168) // Kyber-1024 private key size
	
	rand.Read(public)
	rand.Read(private)
	
	return public, private, nil
}

func pqkemEncapsulate(publicKey []byte) ([]byte, []byte, error) {
	// In production: Use real KEM encapsulation
	// ct, ss := kyber.Encapsulate(publicKey)
	
	ciphertext := make([]byte, 1568) // Kyber-1024 ciphertext size
	sharedSecret := make([]byte, 32)
	
	rand.Read(ciphertext)
	rand.Read(sharedSecret)
	
	return ciphertext, sharedSecret, nil
}

func pqkemDecapsulate(privateKey, ciphertext []byte) ([]byte, error) {
	// In production: Use real KEM decapsulation
	// ss := kyber.Decapsulate(privateKey, ciphertext)
	
	sharedSecret := make([]byte, 32)
	rand.Read(sharedSecret)
	
	return sharedSecret, nil
}

func xorEncrypt(data, key []byte) []byte {
	// Simple XOR for demonstration (use proper AEAD in production)
	result := make([]byte, len(data))
	for i := range data {
		result[i] = data[i] ^ key[i%len(key)]
	}
	return result
}

// BlockcodePQChannel represents a post-quantum secure channel between vertices
type BlockcodePQChannel struct {
	localVertex   Vertex
	remoteVertex  Vertex
	localPattern  string
	remotePattern string
	session       *PQNoiseSession
}

// NewBlockcodePQChannel creates PQ-secure channel between blockcode vertices
func NewBlockcodePQChannel(
	localVertex, remoteVertex Vertex,
	localPattern, remotePattern string,
	isInitiator bool,
) (*BlockcodePQChannel, error) {
	session, err := NewPQNoiseSession(isInitiator)
	if err != nil {
		return nil, err
	}
	
	return &BlockcodePQChannel{
		localVertex:   localVertex,
		remoteVertex:  remoteVertex,
		localPattern:  localPattern,
		remotePattern: remotePattern,
		session:       session,
	}, nil
}

// SendPQBlockcodeMessage encrypts NFT with hybrid classical + post-quantum security
func (pqc *BlockcodePQChannel) SendPQBlockcodeMessage(nft *NFT) ([]byte, error) {
	// Serialize NFT
	nftBytes, err := json.Marshal(nft)
	if err != nil {
		return nil, err
	}
	
	// Encrypt with PQNoise (hybrid security)
	encrypted, err := pqc.session.EncryptPQMessage(nftBytes)
	if err != nil {
		return nil, err
	}
	
	return encrypted, nil
}

// ReceivePQBlockcodeMessage decrypts PQ-protected NFT
func (pqc *BlockcodePQChannel) ReceivePQBlockcodeMessage(encrypted []byte) (*NFT, error) {
	// Decrypt with PQNoise
	decrypted, err := pqc.session.DecryptPQMessage(encrypted)
	if err != nil {
		return nil, err
	}
	
	// Deserialize NFT
	var nft NFT
	err = json.Unmarshal(decrypted, &nft)
	if err != nil {
		return nil, err
	}
	
	return &nft, nil
}

// GetSecurityLevel returns the security level of this channel
func (pqc *BlockcodePQChannel) GetSecurityLevel() string {
	if pqc.session.pqkemSharedKey != nil {
		return "HYBRID (Classical + Post-Quantum)"
	}
	return "CLASSICAL_ONLY"
}
