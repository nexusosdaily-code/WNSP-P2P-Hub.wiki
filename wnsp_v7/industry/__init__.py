"""
NexusOS Industry Adapters

Domain-specific adapters built on the universal Lambda Boson substrate.
Each adapter translates industry operations into substrate transactions
while enforcing sector-specific policy packs.

Supported Industries:
- Energy: Power grid, utilities, metering
- Security: Access control, secure communications
- Military: Command & control, logistics
- SupplyChain: Provenance, logistics, trade
- Environmental: Extraction, restoration, carbon tracking
- CommunityHealth: Nutrition, fitness, education, infrastructure for ALL peoples

Usage:
    from wnsp_v7.industry import EnergyAdapter, CommunityHealthAdapter
    
    adapter = EnergyAdapter()
    result = adapter.generate_power(generator_id, megawatts, attestations)
    
    health = CommunityHealthAdapter()
    result = health.register_community(community_id, name, ...)
"""

from .base import IndustryAdapter, load_sector_policy, SectorPolicy
from .energy import EnergyAdapter
from .security import SecurityAdapter
from .military import MilitaryAdapter
from .supply_chain import SupplyChainAdapter
from .environmental import EnvironmentalAdapter
from .community_health import CommunityHealthAdapter, ProgramType, DeviceType, ColorblindType

__all__ = [
    'IndustryAdapter',
    'load_sector_policy',
    'SectorPolicy',
    'EnergyAdapter',
    'SecurityAdapter',
    'MilitaryAdapter',
    'SupplyChainAdapter',
    'EnvironmentalAdapter',
    'CommunityHealthAdapter',
    'ProgramType',
    'DeviceType',
    'ColorblindType'
]

__version__ = '1.3.0'
