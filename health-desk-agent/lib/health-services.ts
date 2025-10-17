import { supabase, HealthRecord, Medication, Appointment } from './supabase'

// Health Records Services
export const healthRecordService = {
  // Get all health records for a user
  async getHealthRecords(userId: string): Promise<HealthRecord[]> {
    const { data, error } = await supabase
      .from('health_records')
      .select('*')
      .eq('user_id', userId)
      .order('created_at', { ascending: false })

    if (error) {
      console.error('Error fetching health records:', error)
      throw error
    }

    return data || []
  },

  // Get health records by type
  async getHealthRecordsByType(userId: string, type: HealthRecord['type']): Promise<HealthRecord[]> {
    const { data, error } = await supabase
      .from('health_records')
      .select('*')
      .eq('user_id', userId)
      .eq('type', type)
      .order('date', { ascending: false })

    if (error) {
      console.error('Error fetching health records by type:', error)
      throw error
    }

    return data || []
  },

  // Create a new health record
  async createHealthRecord(record: Omit<HealthRecord, 'id' | 'created_at' | 'updated_at'>): Promise<HealthRecord> {
    const { data, error } = await supabase
      .from('health_records')
      .insert([record])
      .select()
      .single()

    if (error) {
      console.error('Error creating health record:', error)
      throw error
    }

    return data
  },

  // Update a health record
  async updateHealthRecord(id: string, updates: Partial<HealthRecord>): Promise<HealthRecord> {
    const { data, error } = await supabase
      .from('health_records')
      .update(updates)
      .eq('id', id)
      .select()
      .single()

    if (error) {
      console.error('Error updating health record:', error)
      throw error
    }

    return data
  },

  // Delete a health record
  async deleteHealthRecord(id: string): Promise<void> {
    const { error } = await supabase
      .from('health_records')
      .delete()
      .eq('id', id)

    if (error) {
      console.error('Error deleting health record:', error)
      throw error
    }
  }
}

// Medications Services
export const medicationService = {
  // Get all medications for a user
  async getMedications(userId: string, activeOnly: boolean = false): Promise<Medication[]> {
    let query = supabase
      .from('medications')
      .select('*')
      .eq('user_id', userId)

    if (activeOnly) {
      query = query.eq('is_active', true)
    }

    const { data, error } = await query.order('created_at', { ascending: false })

    if (error) {
      console.error('Error fetching medications:', error)
      throw error
    }

    return data || []
  },

  // Create a new medication
  async createMedication(medication: Omit<Medication, 'id' | 'created_at' | 'updated_at'>): Promise<Medication> {
    const { data, error } = await supabase
      .from('medications')
      .insert([medication])
      .select()
      .single()

    if (error) {
      console.error('Error creating medication:', error)
      throw error
    }

    return data
  },

  // Update a medication
  async updateMedication(id: string, updates: Partial<Medication>): Promise<Medication> {
    const { data, error } = await supabase
      .from('medications')
      .update(updates)
      .eq('id', id)
      .select()
      .single()

    if (error) {
      console.error('Error updating medication:', error)
      throw error
    }

    return data
  },

  // Delete a medication
  async deleteMedication(id: string): Promise<void> {
    const { error } = await supabase
      .from('medications')
      .delete()
      .eq('id', id)

    if (error) {
      console.error('Error deleting medication:', error)
      throw error
    }
  },

  // Mark medication as inactive
  async deactivateMedication(id: string): Promise<Medication> {
    return this.updateMedication(id, { is_active: false })
  }
}

// Appointments Services
export const appointmentService = {
  // Get all appointments for a user
  async getAppointments(userId: string, futureOnly: boolean = false): Promise<Appointment[]> {
    let query = supabase
      .from('appointments')
      .select('*')
      .eq('user_id', userId)

    if (futureOnly) {
      const today = new Date().toISOString().split('T')[0]
      query = query.gte('appointment_date', today)
    }

    const { data, error } = await query.order('appointment_date', { ascending: true })

    if (error) {
      console.error('Error fetching appointments:', error)
      throw error
    }

    return data || []
  },

  // Create a new appointment
  async createAppointment(appointment: Omit<Appointment, 'id' | 'created_at' | 'updated_at'>): Promise<Appointment> {
    const { data, error } = await supabase
      .from('appointments')
      .insert([appointment])
      .select()
      .single()

    if (error) {
      console.error('Error creating appointment:', error)
      throw error
    }

    return data
  },

  // Update an appointment
  async updateAppointment(id: string, updates: Partial<Appointment>): Promise<Appointment> {
    const { data, error } = await supabase
      .from('appointments')
      .update(updates)
      .eq('id', id)
      .select()
      .single()

    if (error) {
      console.error('Error updating appointment:', error)
      throw error
    }

    return data
  },

  // Delete an appointment
  async deleteAppointment(id: string): Promise<void> {
    const { error } = await supabase
      .from('appointments')
      .delete()
      .eq('id', id)

    if (error) {
      console.error('Error deleting appointment:', error)
      throw error
    }
  },

  // Mark appointment as completed
  async markAppointmentCompleted(id: string): Promise<Appointment> {
    return this.updateAppointment(id, { status: 'completed' })
  },

  // Cancel an appointment
  async cancelAppointment(id: string): Promise<Appointment> {
    return this.updateAppointment(id, { status: 'cancelled' })
  }
}

// Real-time subscriptions
export const subscriptionService = {
  // Subscribe to health records changes
  subscribeToHealthRecords(userId: string, callback: (payload: any) => void) {
    return supabase
      .channel('health_records_changes')
      .on(
        'postgres_changes',
        {
          event: '*',
          schema: 'public',
          table: 'health_records',
          filter: `user_id=eq.${userId}`
        },
        callback
      )
      .subscribe()
  },

  // Subscribe to medications changes
  subscribeToMedications(userId: string, callback: (payload: any) => void) {
    return supabase
      .channel('medications_changes')
      .on(
        'postgres_changes',
        {
          event: '*',
          schema: 'public',
          table: 'medications',
          filter: `user_id=eq.${userId}`
        },
        callback
      )
      .subscribe()
  },

  // Subscribe to appointments changes
  subscribeToAppointments(userId: string, callback: (payload: any) => void) {
    return supabase
      .channel('appointments_changes')
      .on(
        'postgres_changes',
        {
          event: '*',
          schema: 'public',
          table: 'appointments',
          filter: `user_id=eq.${userId}`
        },
        callback
      )
      .subscribe()
  }
}