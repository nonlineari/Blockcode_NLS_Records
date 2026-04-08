"""Tesseract protocol factory for blockcode NFT routing."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from blockcode_nft_client import BlockcodeNFTClient


class TesseractProtocolBase(ABC):
    """Abstract base for tesseract-specific NFT implementations."""
    
    def __init__(self, protocol: str, network: str, local_vertex: List[int]):
        """Initialize tesseract protocol base.
        
        Args:
            protocol: Protocol name ('tesseract')
            network: Network name (main, test, local)
            local_vertex: Local position on tesseract [x, y, z, t]
        """
        self.protocol = protocol
        self.network = network
        self.local_vertex = local_vertex
    
    @abstractmethod
    def mint_nft(self, *args, **kwargs) -> Optional[Dict[str, Any]]:
        """Mint an NFT on the tesseract."""
        pass
    
    @abstractmethod
    def transfer_nft(self, *args, **kwargs) -> Optional[Dict[str, Any]]:
        """Transfer an NFT on the tesseract."""
        pass
    
    @abstractmethod
    def get_nft_metadata(self, pattern_code: str) -> Optional[Dict[str, Any]]:
        """Get NFT metadata."""
        pass
    
    @abstractmethod
    def get_nft_owner(self, pattern_code: str) -> Optional[str]:
        """Get NFT owner blockcode pattern."""
        pass
    
    @abstractmethod
    def calculate_path(self, from_vertex: List[int], to_vertex: List[int]) -> List[str]:
        """Calculate path between vertices."""
        pass


class TesseractNFTProtocol(TesseractProtocolBase):
    """Tesseract NFT protocol implementation using blockcode client."""
    
    def __init__(self, network: str = "main", local_vertex: List[int] = None):
        """Initialize tesseract NFT protocol.
        
        Args:
            network: Network name
            local_vertex: Local vertex position
        """
        local_vertex = local_vertex or [0, 0, 0, 0]
        super().__init__("tesseract", network, local_vertex)
        
        # Create blockcode client
        self.client = BlockcodeNFTClient(
            tesseract_id=f"tesseract-{network}",
            local_vertex=local_vertex
        )
    
    def mint_nft(self, 
                 pattern_code: str,
                 vertex: List[int],
                 owner_pattern: str,
                 metadata: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Mint an NFT on the tesseract."""
        try:
            return self.client.mint_nft(
                pattern_code=pattern_code,
                vertex=vertex,
                owner_pattern=owner_pattern,
                metadata=metadata
            )
        except Exception as e:
            print(f"Minting error: {e}")
            return None
    
    def transfer_nft(self,
                    pattern_code: str,
                    from_vertex: List[int],
                    to_vertex: List[int],
                    new_owner_pattern: str) -> Optional[Dict[str, Any]]:
        """Transfer an NFT on the tesseract."""
        try:
            return self.client.transfer_nft(
                pattern_code=pattern_code,
                from_vertex=from_vertex,
                to_vertex=to_vertex,
                new_owner_pattern=new_owner_pattern
            )
        except Exception as e:
            print(f"Transfer error: {e}")
            return None
    
    def get_nft_metadata(self, pattern_code: str) -> Optional[Dict[str, Any]]:
        """Get NFT metadata."""
        nft = self.client.get_nft_by_pattern(pattern_code)
        return nft.get("metadata") if nft else None
    
    def get_nft_owner(self, pattern_code: str) -> Optional[str]:
        """Get NFT owner blockcode pattern."""
        nft = self.client.get_nft_by_pattern(pattern_code)
        return nft.get("owner_pattern") if nft else None
    
    def calculate_path(self, from_vertex: List[int], to_vertex: List[int]) -> List[str]:
        """Calculate path between vertices."""
        return self.client.calculate_path(from_vertex, to_vertex)


class TesseractProtocolFactory:
    """Factory for creating tesseract-specific NFT clients."""
    
    _clients = {}
    
    @staticmethod
    def create_client(protocol: str, **kwargs) -> TesseractProtocolBase:
        """Create a tesseract protocol client.
        
        Args:
            protocol: Protocol type ('tesseract', 'tesseract-distributed')
            **kwargs: Protocol-specific configuration
            
        Returns:
            Protocol-specific NFT client
            
        Raises:
            ValueError: If protocol is not supported
        """
        protocol = protocol.lower()
        
        if protocol == 'tesseract':
            network = kwargs.get('network', 'main')
            local_vertex = kwargs.get('local_vertex', [0, 0, 0, 0])
            
            return TesseractNFTProtocol(
                network=network,
                local_vertex=local_vertex
            )
        
        elif protocol == 'tesseract-distributed':
            # Distributed tesseract with NoiseSocket
            network = kwargs.get('network', 'main')
            local_vertex = kwargs.get('local_vertex', [0, 0, 0, 0])
            peer_vertices = kwargs.get('peer_vertices', [])
            
            # Would create distributed client with NoiseSocket here
            print(f"Distributed tesseract with {len(peer_vertices)} peers")
            return TesseractNFTProtocol(network, local_vertex)
        
        else:
            raise ValueError(f"Unsupported protocol: {protocol}")
    
    @staticmethod
    def get_cached_client(protocol: str, **kwargs) -> TesseractProtocolBase:
        """Get or create a cached client instance.
        
        Args:
            protocol: Protocol type
            **kwargs: Configuration options
            
        Returns:
            Cached or new protocol client
        """
        network = kwargs.get('network', 'main')
        local_vertex = tuple(kwargs.get('local_vertex', [0, 0, 0, 0]))
        cache_key = f"{protocol}_{network}_{local_vertex}"
        
        if cache_key not in TesseractProtocolFactory._clients:
            TesseractProtocolFactory._clients[cache_key] = \
                TesseractProtocolFactory.create_client(protocol, **kwargs)
        
        return TesseractProtocolFactory._clients[cache_key]
    
    @staticmethod
    def clear_cache():
        """Clear all cached clients."""
        TesseractProtocolFactory._clients.clear()
    
    @staticmethod
    def list_supported_protocols() -> List[str]:
        """List supported tesseract protocols.
        
        Returns:
            List of supported protocol names
        """
        return ['tesseract', 'tesseract-distributed']


class MultiVertexNFTManager:
    """Manager for working with NFTs across multiple tesseract vertices."""
    
    def __init__(self):
        """Initialize multi-vertex manager."""
        self.clients = {}
    
    def initialize(self, config: Dict[str, Any]):
        """Initialize clients for configured vertices.
        
        Args:
            config: Configuration dictionary
            
            Example:
                {
                    'vertex_0': {
                        'network': 'main',
                        'local_vertex': [0, 0, 0, 0]
                    },
                    'vertex_1': {
                        'network': 'main',
                        'local_vertex': [1, 0, 0, 0]
                    }
                }
        """
        for vertex_name, settings in config.items():
            self.clients[vertex_name] = TesseractProtocolFactory.create_client(
                'tesseract',
                **settings
            )
            print(f"✓ Tesseract client initialized at {settings['local_vertex']}")
    
    def mint_across_vertices(self,
                            vertices: List[List[int]],
                            pattern_prefix: str,
                            owner_pattern: str,
                            metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Mint related NFTs across multiple vertices.
        
        Args:
            vertices: List of vertices to mint at
            pattern_prefix: Pattern prefix (will add vertex suffix)
            owner_pattern: Owner blockcode pattern
            metadata: NFT metadata
            
        Returns:
            Dictionary with results for each vertex
        """
        results = {}
        
        for i, vertex in enumerate(vertices):
            # Create unique pattern for each vertex
            pattern = f"{pattern_prefix}.V{i}"
            
            try:
                # Get client for nearest vertex
                client = self._get_nearest_client(vertex)
                
                result = client.mint_nft(
                    pattern_code=pattern,
                    vertex=vertex,
                    owner_pattern=owner_pattern,
                    metadata=metadata
                )
                
                results[str(vertex)] = result if result else {
                    'success': False,
                    'error': 'Minting failed'
                }
            except Exception as e:
                results[str(vertex)] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    def _get_nearest_client(self, target_vertex: List[int]):
        """Get client with nearest local_vertex to target."""
        # Simple: return first client
        # TODO: Calculate actual nearest vertex
        return list(self.clients.values())[0] if self.clients else None
    
    def get_client_at_vertex(self, vertex: List[int]):
        """Get client at specific vertex.
        
        Args:
            vertex: Vertex position
            
        Returns:
            Client at vertex or None
        """
        for client in self.clients.values():
            if client.local_vertex == vertex:
                return client
        return None
    
    def list_initialized_vertices(self) -> List[List[int]]:
        """List initialized vertex positions.
        
        Returns:
            List of vertex coordinates
        """
        return [client.local_vertex for client in self.clients.values()]


def create_tesseract_nft_manager(config: Dict[str, Any]) -> MultiVertexNFTManager:
    """Create and initialize a multi-vertex NFT manager.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Initialized MultiVertexNFTManager
    """
    manager = MultiVertexNFTManager()
    manager.initialize(config)
    return manager
