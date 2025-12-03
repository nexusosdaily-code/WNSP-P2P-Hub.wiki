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

Usage:
    from wnsp_v7.industry import EnergyAdapter, EnvironmentalAdapter
    
    adapter = EnergyAdapter()
    result = adapter.generate_power(generator_id, megawatts, attestations)
    
    env = EnvironmentalAdapter()
    result = env.apply_for_permit(company_id, site_id, ...)
"""

from .base import IndustryAdapter, load_sector_policy, SectorPolicy
from .energy import EnergyAdapter
from .security import SecurityAdapter
from .military import MilitaryAdapter
from .supply_chain import SupplyChainAdapter
from .environmental import EnvironmentalAdapter

__all__ = [
    'IndustryAdapter',
    'load_sector_policy',
    'SectorPolicy',
    'EnergyAdapter',
    'SecurityAdapter',
    'MilitaryAdapter',
    'SupplyChainAdapter',
    'EnvironmentalAdapter'
]

__version__ = '1.1.0'
