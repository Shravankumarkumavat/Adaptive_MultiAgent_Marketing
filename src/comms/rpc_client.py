import asyncio
import aiohttp
import websockets
import json
import time
import os
from typing import Dict, Any, Optional
from utils.output_logger import OutputLogger

class MCPClient:
    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.ws_url = server_url.replace('http', 'ws') + '/ws'
        self.session = None
        self.ws_connection = None
        
        # Initialize output logger
        data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "raw")
        self.output_logger = OutputLogger(data_dir)
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
        if self.ws_connection:
            await self.ws_connection.close()
    
    async def call_rpc_http(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make HTTP JSON-RPC call"""
        request = {
            'jsonrpc': '2.0',
            'method': method,
            'params': params,
            'id': 1
        }
        
        start_time = time.time()
        async with self.session.post(f"{self.server_url}/rpc", json=request) as response:
            result = await response.json()
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Log RPC call
            self.output_logger.log_rpc_call(
                method=method,
                transport="HTTP",
                source_agent_type="Client",
                target_resource="mcp://server",
                duration_ms=duration_ms,
                status_code=response.status,
                params_bytes=len(json.dumps(params))
            )
            
            return result.get('result', {})
    
    async def call_rpc_websocket(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make WebSocket JSON-RPC call"""
        if not self.ws_connection:
            self.ws_connection = await websockets.connect(self.ws_url)
        
        request = {
            'jsonrpc': '2.0',
            'method': method,
            'params': params,
            'id': 1
        }
        
        start_time = time.time()
        await self.ws_connection.send(json.dumps(request))
        response = await self.ws_connection.recv()
        duration_ms = int((time.time() - start_time) * 1000)
        result = json.loads(response)
        
        # Log WebSocket RPC call
        self.output_logger.log_rpc_call(
            method=method,
            transport="WebSocket",
            source_agent_type="Client",
            target_resource="mcp://server",
            duration_ms=duration_ms,
            status_code=200,  # WebSocket doesn't have HTTP status codes
            params_bytes=len(json.dumps(params))
        )
        
        return result.get('result', {})
    
    async def get_lead_data(self, lead_id: str, transport="http") -> Dict[str, Any]:
        """Get lead data via specified transport"""
        if transport == "websocket":
            return await self.call_rpc_websocket("leads.get", {"lead_id": lead_id})
        return await self.call_rpc_http("leads.get", {"lead_id": lead_id})
    
    async def store_memory(self, memory_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Store memory data"""
        return await self.call_rpc_http("memory.store", {
            "type": memory_type,
            "data": data
        })
