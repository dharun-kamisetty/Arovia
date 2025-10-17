"""Supabase service for database operations."""

import structlog
from supabase import create_client, Client
from typing import Optional, List, Dict, Any
from datetime import datetime, date

from app.config import settings

logger = structlog.get_logger()

class SupabaseService:
    """Service for Supabase database operations."""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Supabase client."""
        if not settings.supabase_url or not settings.supabase_key:
            logger.warning("Supabase URL or key not configured")
            return
        
        try:
            self.client = create_client(
                supabase_url=settings.supabase_url,
                supabase_key=settings.supabase_key
            )
            logger.info("Supabase client initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize Supabase client", error=str(e))
    
    def is_available(self) -> bool:
        """Check if Supabase client is available."""
        return self.client is not None
    
    # User Profile Operations
    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user profile by ID."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('user_profiles').select('*').eq('id', user_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to get user profile", user_id=user_id, error=str(e))
            return None
    
    async def create_user_profile(self, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new user profile."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('user_profiles').insert(user_data).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to create user profile", error=str(e))
            return None
    
    async def update_user_profile(self, user_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update user profile."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('user_profiles').update(updates).eq('id', user_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to update user profile", user_id=user_id, error=str(e))
            return None
    
    # Health Records Operations
    async def get_health_records(self, user_id: str, record_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get health records for a user."""
        if not self.is_available():
            return []
        
        try:
            query = self.client.table('health_records').select('*').eq('user_id', user_id)
            if record_type:
                query = query.eq('record_type', record_type)
            
            response = query.order('created_at', desc=True).execute()
            return response.data or []
        except Exception as e:
            logger.error("Failed to get health records", user_id=user_id, error=str(e))
            return []
    
    async def create_health_record(self, record_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new health record."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('health_records').insert(record_data).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to create health record", error=str(e))
            return None
    
    async def update_health_record(self, record_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a health record."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('health_records').update(updates).eq('id', record_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to update health record", record_id=record_id, error=str(e))
            return None
    
    async def delete_health_record(self, record_id: str) -> bool:
        """Delete a health record."""
        if not self.is_available():
            return False
        
        try:
            self.client.table('health_records').delete().eq('id', record_id).execute()
            return True
        except Exception as e:
            logger.error("Failed to delete health record", record_id=record_id, error=str(e))
            return False
    
    # Medications Operations
    async def get_medications(self, user_id: str, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get medications for a user."""
        if not self.is_available():
            return []
        
        try:
            query = self.client.table('medications').select('*').eq('user_id', user_id)
            if active_only:
                query = query.eq('is_active', True)
            
            response = query.order('created_at', desc=True).execute()
            return response.data or []
        except Exception as e:
            logger.error("Failed to get medications", user_id=user_id, error=str(e))
            return []
    
    async def create_medication(self, medication_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new medication record."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('medications').insert(medication_data).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to create medication", error=str(e))
            return None
    
    async def update_medication(self, medication_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a medication record."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('medications').update(updates).eq('id', medication_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to update medication", medication_id=medication_id, error=str(e))
            return None
    
    async def delete_medication(self, medication_id: str) -> bool:
        """Delete a medication record."""
        if not self.is_available():
            return False
        
        try:
            self.client.table('medications').delete().eq('id', medication_id).execute()
            return True
        except Exception as e:
            logger.error("Failed to delete medication", medication_id=medication_id, error=str(e))
            return False
    
    # Appointments Operations
    async def get_appointments(self, user_id: str, future_only: bool = False) -> List[Dict[str, Any]]:
        """Get appointments for a user."""
        if not self.is_available():
            return []
        
        try:
            query = self.client.table('appointments').select('*').eq('user_id', user_id)
            if future_only:
                today = date.today().isoformat()
                query = query.gte('appointment_date', today)
            
            response = query.order('appointment_date', desc=False).execute()
            return response.data or []
        except Exception as e:
            logger.error("Failed to get appointments", user_id=user_id, error=str(e))
            return []
    
    async def create_appointment(self, appointment_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new appointment."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('appointments').insert(appointment_data).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to create appointment", error=str(e))
            return None
    
    async def update_appointment(self, appointment_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an appointment."""
        if not self.is_available():
            return None
        
        try:
            response = self.client.table('appointments').update(updates).eq('id', appointment_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error("Failed to update appointment", appointment_id=appointment_id, error=str(e))
            return None
    
    async def delete_appointment(self, appointment_id: str) -> bool:
        """Delete an appointment."""
        if not self.is_available():
            return False
        
        try:
            self.client.table('appointments').delete().eq('id', appointment_id).execute()
            return True
        except Exception as e:
            logger.error("Failed to delete appointment", appointment_id=appointment_id, error=str(e))
            return False


# Global instance
supabase_service = SupabaseService()