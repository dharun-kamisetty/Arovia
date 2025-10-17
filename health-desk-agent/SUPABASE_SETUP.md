# Supabase Integration Setup

This document outlines how to set up and configure Supabase for the Health Desk Agent application.

## Prerequisites

- Supabase account
- Python environment with required dependencies

## Setup Steps

### 1. Create Supabase Project

1. Go to [Supabase](https://supabase.com) and create a new project
2. Note down your project URL and API keys

### 2. Environment Configuration

Update your `.env.local` file with your Supabase credentials:

```bash
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

### 3. Database Schema Setup

Run the SQL schema in your Supabase SQL Editor:

1. Open the Supabase dashboard
2. Navigate to SQL Editor
3. Copy and paste the contents of `supabase/schema.sql`
4. Execute the SQL script

This will create:
- `user_profiles` table for user information
- `health_records` table for general health records
- `medications` table for medication tracking
- `appointments` table for appointment management
- Row Level Security (RLS) policies for data protection
- Automatic triggers for timestamp updates

### 4. Authentication Setup

The application uses Supabase Auth for user management:

- Users can register and login through the API endpoints
- JWT tokens are handled automatically
- Row Level Security ensures users only access their own data

### 5. API Endpoints

The following endpoints are available for health records management:

#### Health Records
- `GET /api/v1/health/health-records` - Get user's health records
- `POST /api/v1/health/health-records` - Create new health record
- `PUT /api/v1/health/health-records/{id}` - Update health record
- `DELETE /api/v1/health/health-records/{id}` - Delete health record

#### Medications
- `GET /api/v1/health/medications` - Get user's medications
- `POST /api/v1/health/medications` - Add new medication
- `PUT /api/v1/health/medications/{id}` - Update medication
- `DELETE /api/v1/health/medications/{id}` - Delete medication

#### Appointments
- `GET /api/v1/health/appointments` - Get user's appointments
- `POST /api/v1/health/appointments` - Schedule new appointment
- `PUT /api/v1/health/appointments/{id}` - Update appointment
- `DELETE /api/v1/health/appointments/{id}` - Cancel appointment

### 6. Data Types

#### Health Record Types
- `medical_history`
- `current_medications`
- `allergies`
- `vital_signs`
- `lab_results`
- `appointment`

#### Appointment Types
- `consultation`
- `follow_up`
- `emergency`
- `routine_checkup`

#### Appointment Status
- `scheduled`
- `completed`
- `cancelled`
- `no_show`

## Features

### Security
- Row Level Security (RLS) ensures users can only access their own data
- JWT-based authentication
- Service role key for admin operations

### Real-time Updates
The Supabase service includes methods for real-time subscriptions to database changes, enabling collaborative features.

### Data Validation
- Pydantic models for request/response validation
- Database constraints for data integrity
- Proper error handling and logging

## Testing

You can test the API endpoints using:
- Swagger UI at `/docs` (when debug mode is enabled)
- Postman or similar API testing tools
- The included test suite

## Troubleshooting

### Common Issues

1. **Connection Errors**
   - Verify SUPABASE_URL and SUPABASE_KEY are correct
   - Check network connectivity

2. **Permission Errors**
   - Ensure RLS policies are properly configured
   - Check user authentication status

3. **Schema Errors**
   - Verify database schema was created correctly
   - Check for missing tables or columns

### Logging

The application uses structured logging. Check application logs for detailed error information:

```bash
# Run the application with debug logging
LOG_LEVEL=DEBUG python main.py
```

## Production Considerations

1. **Environment Variables**: Use proper secret management for production
2. **Rate Limiting**: Configure appropriate rate limits
3. **Backup**: Set up automated database backups
4. **Monitoring**: Implement proper monitoring and alerting
5. **SSL**: Ensure all connections use HTTPS

## Support

For issues related to:
- Supabase configuration: Check Supabase documentation
- API endpoints: Review the FastAPI documentation at `/docs`
- Database schema: Refer to `supabase/schema.sql`