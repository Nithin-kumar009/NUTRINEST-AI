# NUTRINEST AI API Documentation

## Overview

The NUTRINEST AI API provides REST endpoints for all frontend functionality. All API endpoints are versioned under `/api/` and require authentication via JWT token in the Authorization header.

**Base URL:** `https://api.nutrinest.ai`

**Authentication:** Bearer token via Supabase Auth

**Content-Type:** `application/json`

## Authentication Endpoints

### POST /api/auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123!",
  "full_name": "John Doe"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00Z",
  "is_active": true
}
```

### POST /api/auth/login
Authenticate and obtain access token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123!"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### POST /api/auth/logout
Invalidate current session.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "message": "Successfully logged out"
}
```

### GET /api/auth/me
Get current user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00Z",
  "is_active": true
}
```

## Profile Endpoints

### GET /api/profile
Get user's health profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "user_id": "uuid",
  "full_name": "John Doe",
  "gender": "male",
  "age": 35,
  "height_cm": 175.0,
  "weight_kg": 70.0,
  "activity_level": "moderately_active",
  "dietary_preference": "omnivore",
  "meal_frequency": "three",
  "nutrition_goals": "Build muscle and lose fat",
  "bmi": 22.86,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### POST /api/profile
Create user profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "user_id": "uuid",
  "full_name": "John Doe",
  "gender": "male",
  "height_cm": 175,
  "weight_kg": 70,
  "activity_level": "moderately_active",
  "dietary_preference": "omnivore",
  "meal_frequency": "three",
  "nutrition_goals": "Build muscle and lose fat"
}
```

**Response:** `201 Created`

### PUT /api/profile
Update user profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "height_cm": 176,
  "weight_kg": 68.5
}
```

**Response:** `200 OK`

## Health Information Endpoints

### GET /api/health/conditions
List user's health conditions.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "condition_name": "Type 2 Diabetes",
    "is_active": true,
    "notes": "Diagnosed 2020",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### POST /api/health/conditions
Add a health condition.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "condition_name": "High Blood Pressure",
  "is_active": true,
  "notes": "Controlled with medication"
}
```

**Response:** `201 Created`

### DELETE /api/health/conditions/{condition_id}
Remove a health condition.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

### GET /api/health/allergies
List user's food allergies.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "allergen_name": "Peanuts",
    "severity": "severe",
    "reaction_notes": "Anaphylaxis risk",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### POST /api/health/allergies
Add a food allergy.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "allergen_name": "Shellfish",
  "severity": "mild",
  "reaction_notes": "Occasional stomach upset"
}
```

**Response:** `201 Created`

## Food Endpoints

### GET /api/foods/search
Search for food items.

**Query Parameters:**
- `q` (required): Search query
- `max_results` (optional): Maximum results (default: 10, max: 50)

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
[
  {
    "id": "usda_173944",
    "name": "Brown rice, long grain, raw",
    "description": "Grains",
    "source": "usda",
    "provider_id": "173944"
  }
]
```

### GET /api/foods/{food_id}
Get detailed nutrition information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "usda_173944",
  "name": "Brown rice, long grain, raw",
  "description": "Grains",
  "calories": 355,
  "protein_g": 7.5,
  "carbs_g": 77.0,
  "fat_g": 3.4,
  "fiber_g": 3.5,
  "source": "usda",
  "provider_id": "173944",
  "nutrients": [
    {
      "name": "Energy",
      "amount": 355,
      "unit": "kcal",
      "source": "usda"
    },
    // More nutrients...
  ],
  "data_retrieved_date": "2024-01-01T00:00:00Z",
  "license_info": "Public domain data from USDA FoodData Central"
}
```

## Meal Plan Endpoints

### GET /api/meals/today
Get today's meal plan.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "uuid",
  "plan_date": "2024-01-15",
  "status": "generated",
  "meals": [
    {
      "meal_type": "breakfast",
      "foods": [
        {
          "food_name": "Oatmeal",
          "portion_grams": 100,
          "estimated_calories": 150,
          "explanation": "High fiber breakfast to start your day"
        }
      ],
      "total_calories": 400,
      "preparation_instructions": "Cook with water or milk",
      "explanation": "Balanced breakfast with slow-releasing energy"
    }
  ],
  "total_calories": 2000,
  "disclaimer": "NUTRINEST AI provides nutrition education..."
}
```

### POST /api/meals/generate
Generate a new meal plan.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "meals": [...],
  "daily_total_calories": 2000,
  "daily_protein_g": 100,
  "daily_carbs_g": 250,
  "daily_fat_g": 70,
  "generated_at": "2024-01-15T00:00:00Z",
  "confidence_score": 0.85,
  "safety_check": "safe",
  "safety_notes": "Generated with standard safety checks.",
  "disclaimer": "NUTRINEST AI provides nutrition education..."
}
```

### POST /api/meals/regenerate
Regenerate todays meal plan.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK` (same as generate)

## Exercise Endpoints

### GET /api/exercise/weekly-plan
Get weekly exercise recommendations.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "activities": [
    {
      "name": "Brisk Walking",
      "category": "cardio",
      "suggested_duration_minutes": 30,
      "frequency_per_week": 5,
      "intensity": "moderate",
      "explanation": "Improves cardiovascular health",
      "safety_warnings": null,
      "equipment_needed": ["comfortable shoes"]
    }
  ],
  "total_weekly_minutes": 150,
  "overall_safety_rating": "safe",
  "disclaimer": "Exercise recommendations are general guidance..."
}
```

### POST /api/activity/log
Log a physical activity.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "activity_type": "walking",
  "duration_minutes": 30,
  "intensity": "moderate",
  "distance_km": 2.5,
  "activity_date": "2024-01-15"
}
```

**Response:** `201 Created`

## Assistant Endpoints

### POST /api/assistant/message
Send a message to the nutrition assistant.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "message": "What are good alternatives to rice?",
  "conversation_id": "uuid" (optional - creates new if not provided)
}
```

**Response:** `200 OK`
```json
{
  "content": "Good alternatives to rice include...",
  "suggestions": ["Quinoa", "Barley", "Millet"],
  "disclaimer": "This is general nutrition information..."
}
```

## Progress Tracking Endpoints

### GET /api/progress/weight
Get weight history.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `start_date` (optional): Filter from date
- `end_date` (optional): Filter to date

**Response:** `200 OK`
```json
{
  "entries": [
    {
      "weight_kg": 70.0,
      "logged_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### POST /api/weight/log
Log a weight measurement.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "weight_kg": 68.5,
  "notes": "Morning measurement"
}
```

### GET /api/progress/analytics
Get progress analytics for charts.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `type`: "weight" | "meals" | "nutrition" | "activity"
- `period": "weekly" | "monthly" | "yearly"

**Response:** `200 OK`
```json
{
  "labels": ["Week 1", "Week 2", "Week 3", "Week 4"],
  "data": [68.5, 69.0, 68.8, 68.2],
  "unit": "kg"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Validation error",
  "errors": {
    "field": "Error message"
  }
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "detail": "Access denied"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded. Try again later."
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

API endpoints have rate limits:

| Endpoint | Limit | Window |
|----------|-------|--------|
| Login | 5 requests | 5 minutes |
| Register | 3 requests | 10 minutes |
| Food Search | 100 requests | 15 minutes |
| Meal Generation | 10 requests | 1 hour |
| Assistant | 50 messages | 1 hour |

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Total requests allowed
- `X-RateLimit-Remaining`: Requests remaining
- `X-RateLimit-Reset`: Reset time (Unix timestamp)