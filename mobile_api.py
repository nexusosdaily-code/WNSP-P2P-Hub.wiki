"""
NexusOS Mobile API

REST API for iOS/Android mobile access via PWA or native apps.
Provides endpoints for wallet, BHLS, mesh networking, and health programs.

Designed for:
- PWA on iOS Safari
- Native app integration
- Offline-first with sync support

GPL v3.0 License — Community Owned, Physics Governed
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import hashlib
import time
import os

app = FastAPI(
    title="NexusOS Mobile API",
    description="Mobile access to NexusOS - BHLS, Wallet, Mesh, Health Programs",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BHLS_MONTHLY_FLOOR = 1150
PLANCK_CONSTANT = 6.62607015e-34
SPEED_OF_LIGHT = 299792458


class WalletCreate(BaseModel):
    device_id: str
    community_id: Optional[str] = None


class WalletResponse(BaseModel):
    wallet_id: str
    balance_nxt: float
    bhls_eligible: bool
    bhls_amount: float
    last_distribution: Optional[str] = None


class BHLSStatus(BaseModel):
    member_id: str
    eligible: bool
    monthly_amount: float
    last_distribution: Optional[str] = None
    next_distribution: str
    distributions_received: int
    total_received: float


class MeshMessage(BaseModel):
    destination: str
    payload: str
    priority: int = 4
    payload_type: str = "text"


class MeshMessageResponse(BaseModel):
    message_id: str
    status: str
    delivered: bool
    queued: bool
    lambda_mass: float


class DeviceRegister(BaseModel):
    device_id: str
    community_id: str
    latitude: float
    longitude: float


class SyncRequest(BaseModel):
    device_id: str
    last_sync: Optional[str] = None


class HealthProgramEnroll(BaseModel):
    member_id: str
    community_id: str
    program_type: str
    name: str
    age: int


_wallets: Dict[str, Dict] = {}
_members: Dict[str, Dict] = {}
_mesh_nodes: Dict[str, Dict] = {}
_message_queue: Dict[str, List[Dict]] = {}
_bhls_history: Dict[str, List[Dict]] = {}


def generate_wallet_id(device_id: str) -> str:
    """Generate NexusOS wallet address."""
    hash_input = f"{device_id}:{time.time()}".encode()
    return "NXS" + hashlib.sha256(hash_input).hexdigest()[:37].upper()


def calculate_lambda_mass(amount_nxt: float) -> float:
    """Calculate Lambda mass for transaction."""
    frequency = 5e14
    energy = PLANCK_CONSTANT * frequency * amount_nxt
    return energy / (SPEED_OF_LIGHT ** 2)


@app.get("/")
async def root():
    """API health check."""
    return {
        "api": "NexusOS Mobile API",
        "version": "1.0.0",
        "status": "online",
        "bhls_floor": BHLS_MONTHLY_FLOOR,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/status")
async def api_status():
    """Get API and network status."""
    return {
        "status": "online",
        "wallets_registered": len(_wallets),
        "members_enrolled": len(_members),
        "mesh_nodes": len(_mesh_nodes),
        "pending_messages": sum(len(q) for q in _message_queue.values()),
        "bhls_floor_nxt": BHLS_MONTHLY_FLOOR,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/wallet/create", response_model=WalletResponse)
async def create_wallet(request: WalletCreate):
    """Create a new NexusOS wallet."""
    wallet_id = generate_wallet_id(request.device_id)
    
    _wallets[wallet_id] = {
        "wallet_id": wallet_id,
        "device_id": request.device_id,
        "community_id": request.community_id,
        "balance_nxt": 0.0,
        "bhls_eligible": True,
        "bhls_amount": BHLS_MONTHLY_FLOOR,
        "created_at": datetime.now().isoformat(),
        "last_distribution": None
    }
    
    return WalletResponse(
        wallet_id=wallet_id,
        balance_nxt=0.0,
        bhls_eligible=True,
        bhls_amount=BHLS_MONTHLY_FLOOR,
        last_distribution=None
    )


@app.get("/api/wallet/{wallet_id}")
async def get_wallet(wallet_id: str):
    """Get wallet details."""
    if wallet_id not in _wallets:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    return _wallets[wallet_id]


@app.get("/api/wallet/{wallet_id}/balance")
async def get_balance(wallet_id: str):
    """Get wallet balance."""
    if wallet_id not in _wallets:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    wallet = _wallets[wallet_id]
    return {
        "wallet_id": wallet_id,
        "balance_nxt": wallet["balance_nxt"],
        "lambda_mass": calculate_lambda_mass(wallet["balance_nxt"])
    }


@app.post("/api/wallet/{wallet_id}/transfer")
async def transfer(wallet_id: str, to_wallet: str, amount: float):
    """Transfer NXT between wallets."""
    if wallet_id not in _wallets:
        raise HTTPException(status_code=404, detail="Source wallet not found")
    
    if to_wallet not in _wallets:
        raise HTTPException(status_code=404, detail="Destination wallet not found")
    
    source = _wallets[wallet_id]
    if source["balance_nxt"] < amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    source["balance_nxt"] -= amount
    _wallets[to_wallet]["balance_nxt"] += amount
    
    return {
        "success": True,
        "from": wallet_id,
        "to": to_wallet,
        "amount": amount,
        "lambda_mass": calculate_lambda_mass(amount),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/bhls/status/{member_id}", response_model=BHLSStatus)
async def bhls_status(member_id: str):
    """Get BHLS distribution status for a member."""
    if member_id not in _members:
        return BHLSStatus(
            member_id=member_id,
            eligible=True,
            monthly_amount=BHLS_MONTHLY_FLOOR,
            last_distribution=None,
            next_distribution=datetime.now().strftime("%Y-%m-01"),
            distributions_received=0,
            total_received=0.0
        )
    
    member = _members[member_id]
    history = _bhls_history.get(member_id, [])
    
    return BHLSStatus(
        member_id=member_id,
        eligible=member.get("bhls_eligible", True),
        monthly_amount=member.get("bhls_amount", BHLS_MONTHLY_FLOOR),
        last_distribution=history[-1]["date"] if history else None,
        next_distribution=datetime.now().strftime("%Y-%m-01"),
        distributions_received=len(history),
        total_received=sum(h["amount"] for h in history)
    )


@app.post("/api/bhls/enroll")
async def bhls_enroll(member_id: str, name: str, age: int, community_id: str):
    """Enroll member for BHLS distribution."""
    bhls_amount = BHLS_MONTHLY_FLOOR
    if age < 18:
        bhls_amount *= 1.25  # Child supplement
    elif age >= 65:
        bhls_amount *= 1.15  # Elder supplement
    
    _members[member_id] = {
        "member_id": member_id,
        "name": name,
        "age": age,
        "community_id": community_id,
        "bhls_eligible": True,
        "bhls_amount": bhls_amount,
        "enrolled_at": datetime.now().isoformat()
    }
    
    _bhls_history[member_id] = []
    
    return {
        "success": True,
        "member_id": member_id,
        "bhls_amount": bhls_amount,
        "supplement": "child" if age < 18 else "elder" if age >= 65 else "none"
    }


@app.post("/api/bhls/distribute/{member_id}")
async def bhls_distribute(member_id: str):
    """Distribute monthly BHLS to member."""
    if member_id not in _members:
        raise HTTPException(status_code=404, detail="Member not enrolled")
    
    member = _members[member_id]
    amount = member["bhls_amount"]
    
    distribution = {
        "date": datetime.now().isoformat(),
        "amount": amount,
        "lambda_mass": calculate_lambda_mass(amount)
    }
    
    if member_id not in _bhls_history:
        _bhls_history[member_id] = []
    _bhls_history[member_id].append(distribution)
    
    return {
        "success": True,
        "member_id": member_id,
        "amount_distributed": amount,
        "lambda_mass": distribution["lambda_mass"],
        "total_distributions": len(_bhls_history[member_id])
    }


@app.post("/api/mesh/register", response_model=Dict)
async def mesh_register(request: DeviceRegister):
    """Register device on mesh network."""
    _mesh_nodes[request.device_id] = {
        "device_id": request.device_id,
        "community_id": request.community_id,
        "location": {
            "lat": request.latitude,
            "lon": request.longitude
        },
        "online": True,
        "last_seen": datetime.now().isoformat(),
        "queued_messages": 0
    }
    
    _message_queue[request.device_id] = []
    
    return {
        "success": True,
        "device_id": request.device_id,
        "registered": True,
        "community_id": request.community_id
    }


@app.post("/api/mesh/send", response_model=MeshMessageResponse)
async def mesh_send(source_device: str, message: MeshMessage):
    """Send message through mesh network."""
    message_id = hashlib.sha256(
        f"{source_device}:{message.destination}:{time.time()}".encode()
    ).hexdigest()[:16]
    
    lambda_mass = calculate_lambda_mass(len(message.payload))
    
    dest_online = message.destination in _mesh_nodes and _mesh_nodes[message.destination].get("online", False)
    
    msg_data = {
        "message_id": message_id,
        "source": source_device,
        "destination": message.destination,
        "payload": message.payload,
        "payload_type": message.payload_type,
        "priority": message.priority,
        "lambda_mass": lambda_mass,
        "created_at": datetime.now().isoformat(),
        "delivered": dest_online
    }
    
    if not dest_online:
        if message.destination not in _message_queue:
            _message_queue[message.destination] = []
        _message_queue[message.destination].append(msg_data)
    
    return MeshMessageResponse(
        message_id=message_id,
        status="delivered" if dest_online else "queued",
        delivered=dest_online,
        queued=not dest_online,
        lambda_mass=lambda_mass
    )


@app.get("/api/mesh/messages/{device_id}")
async def mesh_get_messages(device_id: str):
    """Get pending messages for device."""
    messages = _message_queue.get(device_id, [])
    
    return {
        "device_id": device_id,
        "message_count": len(messages),
        "messages": messages
    }


@app.post("/api/mesh/sync")
async def mesh_sync(request: SyncRequest):
    """Sync device - get pending messages and update status."""
    device_id = request.device_id
    
    if device_id in _mesh_nodes:
        _mesh_nodes[device_id]["online"] = True
        _mesh_nodes[device_id]["last_seen"] = datetime.now().isoformat()
    
    messages = _message_queue.get(device_id, [])
    
    _message_queue[device_id] = []
    
    return {
        "success": True,
        "device_id": device_id,
        "messages_received": len(messages),
        "messages": messages,
        "synced_at": datetime.now().isoformat()
    }


@app.post("/api/mesh/offline/{device_id}")
async def mesh_offline(device_id: str):
    """Mark device as offline."""
    if device_id in _mesh_nodes:
        _mesh_nodes[device_id]["online"] = False
    
    return {"success": True, "device_id": device_id, "status": "offline"}


@app.get("/api/mesh/status/{device_id}")
async def mesh_status(device_id: str):
    """Get mesh node status."""
    if device_id not in _mesh_nodes:
        raise HTTPException(status_code=404, detail="Device not registered")
    
    node = _mesh_nodes[device_id]
    pending = len(_message_queue.get(device_id, []))
    
    return {
        **node,
        "pending_messages": pending
    }


@app.post("/api/health/enroll")
async def health_enroll(request: HealthProgramEnroll):
    """Enroll in health program."""
    enrollment_id = hashlib.sha256(
        f"{request.member_id}:{request.program_type}:{time.time()}".encode()
    ).hexdigest()[:12]
    
    return {
        "success": True,
        "enrollment_id": enrollment_id,
        "member_id": request.member_id,
        "program_type": request.program_type,
        "enrolled_at": datetime.now().isoformat()
    }


@app.get("/api/health/programs")
async def health_programs():
    """Get available health programs."""
    return {
        "programs": [
            {"id": "nutrition", "name": "Nutrition Program", "description": "Food security and nutrition support"},
            {"id": "child_nutrition", "name": "Child Nutrition", "description": "Specialized child nutrition"},
            {"id": "fitness", "name": "Fitness & Wellness", "description": "Community fitness programs"},
            {"id": "health_education", "name": "Health Education", "description": "Health education in local languages"},
            {"id": "medical_devices", "name": "Medical Devices", "description": "Glasses, hearing aids, prosthetics"},
            {"id": "vision_care", "name": "Vision Care", "description": "Eye exams and colorblind glasses"},
            {"id": "maternal_health", "name": "Maternal Health", "description": "Prenatal and postnatal care"},
            {"id": "elder_care", "name": "Elder Care", "description": "Senior health services"}
        ]
    }


@app.get("/api/community/{community_id}")
async def community_info(community_id: str):
    """Get community information."""
    members = [m for m in _members.values() if m.get("community_id") == community_id]
    nodes = [n for n in _mesh_nodes.values() if n.get("community_id") == community_id]
    
    return {
        "community_id": community_id,
        "member_count": len(members),
        "mesh_nodes": len(nodes),
        "online_nodes": sum(1 for n in nodes if n.get("online", False)),
        "total_bhls_monthly": sum(m.get("bhls_amount", BHLS_MONTHLY_FLOOR) for m in members)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
