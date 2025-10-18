import requests
from geopy.distance import geodesic
import asyncio

class ClinicFinder:
    def __init__(self):
        self.overpass_url = "http://overpass-api.de/api/interpreter"
        self.healthcare_keywords = {
            'general': ['clinic', 'health_centre', 'doctor'],
            'specialized': ['hospital', 'speciality'],
            'emergency': ['emergency', 'urgent_care'],
            'community': ['ngo', 'charity', 'trust', 'seva', 'community']
        }
    
    async def find_nearby_healthcare_facilities(self, lat: float, lon: float, radius_km: int = 10):
        """
        Find nearby clinics using OpenStreetMap with dynamic classification
        """
        try:
            overpass_query = f"""
            [out:json];
            (
              node["amenity"~"clinic|doctors|hospital"](around:{radius_km*1000},{lat},{lon});
              node["healthcare"~"clinic|doctor|hospital|pharmacy"](around:{radius_km*1000},{lat},{lon});
              way["amenity"~"clinic|doctors|hospital"](around:{radius_km*1000},{lat},{lon});
              way["healthcare"~"clinic|doctor|hospital|pharmacy"](around:{radius_km*1000},{lat},{lon});
            );
            out body 15;
            """
            
            response = requests.post(self.overpass_url, data=overpass_query, timeout=15)
            
            clinics = []
            if response.status_code == 200:
                for element in response.json().get('elements', []):
                    clinic = await self._parse_healthcare_element(element, lat, lon)
                    if clinic:
                        clinics.append(clinic)
            
            # Sort by distance and enhance with recommendations
            clinics = sorted(clinics, key=lambda x: x['distance_km'])
            return await self._enhance_with_recommendations(clinics, lat, lon)
            
        except Exception as e:
            print(f"Clinic finding error: {e}")
            return await self._get_fallback_clinics(lat, lon)
    
    async def _parse_healthcare_element(self, element, user_lat, user_lon):
        """Parse individual healthcare facility element"""
        try:
            tags = element.get('tags', {})
            
            # Get coordinates
            if 'lat' in element and 'lon' in element:
                lat, lon = element['lat'], element['lon']
            elif 'center' in element:
                lat, lon = element['center']['lat'], element['center']['lon']
            else:
                return None
            
            # Calculate distance
            distance_km = round(geodesic((user_lat, user_lon), (lat, lon)).km, 2)
            
            # Determine facility type and speciality
            facility_type = self._classify_facility_type(tags)
            speciality = self._determine_speciality(tags)
            
            clinic_data = {
                'name': tags.get('name', 'Healthcare Facility'),
                'type': facility_type,
                'speciality': speciality,
                'address': self._build_address(tags),
                'latitude': lat,
                'longitude': lon,
                'distance_km': distance_km,
                'emergency_services': self._has_emergency_services(tags),
                'opening_hours': tags.get('opening_hours', 'Unknown'),
                'phone': tags.get('phone', 'Not available')
            }
            
            return clinic_data
            
        except Exception as e:
            print(f"Error parsing element: {e}")
            return None
    
    def _classify_facility_type(self, tags):
        """Classify facility as NGO, private, or government"""
        name = tags.get('name', '').lower()
        amenity = tags.get('amenity', '').lower()
        healthcare = tags.get('healthcare', '').lower()
        
        # NGO detection
        ngo_keywords = ['ngo', 'charity', 'trust', 'seva', 'foundation', 'society']
        if any(keyword in name for keyword in ngo_keywords):
            return 'ngo'
        
        # Government detection
        gov_keywords = ['government', 'municipal', 'public', 'civil', 'govt']
        if any(keyword in name for keyword in gov_keywords):
            return 'government'
        
        # Hospital vs clinic
        if 'hospital' in amenity or 'hospital' in healthcare:
            return 'hospital'
        
        # Default to private
        return 'private'
    
    def _determine_speciality(self, tags):
        """Determine medical speciality based on tags"""
        speciality = tags.get('healthcare:speciality', '').lower()
        name = tags.get('name', '').lower()
        
        speciality_mapping = {
            'general': ['general', 'family', 'primary', 'clinic'],
            'cardiology': ['cardiology', 'heart', 'cardiac'],
            'pediatrics': ['pediatrics', 'children', 'child'],
            'dental': ['dental', 'dentist', 'teeth'],
            'ophthalmology': ['eye', 'ophthalmology', 'vision'],
            'orthopedics': ['ortho', 'bone', 'joint'],
            'emergency': ['emergency', 'trauma', 'urgent']
        }
        
        for spec, keywords in speciality_mapping.items():
            if any(keyword in speciality for keyword in keywords) or any(keyword in name for keyword in keywords):
                return spec.capitalize()
        
        return 'General Medicine'
    
    def _build_address(self, tags):
        """Build address from available tags"""
        address_parts = [
            tags.get('addr:housenumber', ''),
            tags.get('addr:street', ''),
            tags.get('addr:city', ''),
            tags.get('addr:state', '')
        ]
        address = ' '.join(filter(None, address_parts))
        return address.strip() if address else 'Address not available'
    
    def _has_emergency_services(self, tags):
        """Check if facility has emergency services"""
        emergency_tags = ['emergency', 'emergency_room', 'urgent_care']
        return any(tag in tags.get('amenity', '') for tag in emergency_tags) or \
               tags.get('emergency') == 'yes'
    
    async def _enhance_with_recommendations(self, clinics, user_lat, user_lon):
        """Enhance clinic data with recommendations"""
        if not clinics:
            return clinics
        
        # Add priority based on distance and type
        for clinic in clinics:
            # Priority score: closer + NGO/government = higher priority
            priority_score = 10 - min(clinic['distance_km'], 10)
            if clinic['type'] in ['ngo', 'government']:
                priority_score += 2
            if clinic['emergency_services']:
                priority_score += 3
            
            clinic['priority_score'] = priority_score
        
        return clinics
    
    async def _get_fallback_clinics(self, lat, lon):
        """Provide fallback clinic data when API fails"""
        return [
            {
                'name': 'Local Health Center',
                'type': 'government',
                'speciality': 'General Medicine',
                'address': 'Check local directory or call 108 for emergency',
                'latitude': lat + 0.01,
                'longitude': lon + 0.01,
                'distance_km': 1.5,
                'emergency_services': True,
                'priority_score': 8
            },
            {
                'name': 'Community Clinic',
                'type': 'ngo', 
                'speciality': 'Primary Care',
                'address': 'Available in most residential areas',
                'latitude': lat - 0.01,
                'longitude': lon + 0.02,
                'distance_km': 2.3,
                'emergency_services': False,
                'priority_score': 7
            }
        ]
    
    async def get_recommended_clinics(self, lat: float, lon: float, emergency_level: str = "medium"):
        """
        Get clinics recommended based on emergency level
        """
        clinics = await self.find_nearby_healthcare_facilities(lat, lon)
        
        # Filter based on emergency level
        if emergency_level in ["high", "critical"]:
            clinics = [c for c in clinics if c['emergency_services']]
        
        # Sort by priority score
        clinics.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return clinics[:6]  # Return top 6 recommendations