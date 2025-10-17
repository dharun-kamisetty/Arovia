import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// Types for our database
export interface HealthRecord {
  id: string
  user_id: string
  type: 'medical_history' | 'current_medications' | 'allergies' | 'vital_signs' | 'lab_results' | 'appointment'
  title: string
  description: string
  data: any
  date: string
  created_at: string
  updated_at: string
}

export interface UserProfile {
  id: string
  email: string
  full_name: string
  date_of_birth: string
  gender: string
  phone: string
  emergency_contact: string
  emergency_contact_phone: string
  created_at: string
  updated_at: string
}

export interface Medication {
  id: string
  user_id: string
  name: string
  dosage: string
  frequency: string
  start_date: string
  end_date?: string
  prescribing_doctor: string
  notes?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Appointment {
  id: string
  user_id: string
  title: string
  description?: string
  doctor_name: string
  appointment_date: string
  appointment_time: string
  location: string
  type: 'consultation' | 'follow_up' | 'emergency' | 'routine_checkup'
  status: 'scheduled' | 'completed' | 'cancelled' | 'no_show'
  created_at: string
  updated_at: string
}