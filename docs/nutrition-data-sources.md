# NUTRINEST AI Nutrition Data Sources

## Overview

NUTRINEST AI integrates with multiple nutrition data providers to ensure comprehensive, accurate, and traceable food information. Each source provides different strengths:

| Provider | Coverage | Accuracy | Licensing | Cost |
|----------|----------|----------|-----------|------|
| USDA FoodData Central | Global, comprehensive database | High (research-grade) | Public domain | Free |
| Edamam Food Database | Extensive branded food data | High | Commercial license | Paid |
| Indian Food Composition | India-specific | High (ICMR validated) | Permission required | Paid/Licensed |

## USDA FoodData Central (Primary)

### Overview
The United States Department of Agriculture FoodData Central is the primary nutrition database for NUTRINEST AI. It provides comprehensive nutritional information for over 300,000 foods.

### API Details
- **Base URL:** `https://api.nal.usda.gov/fdc/v1`
- **Documentation:** https://fdc.nal.usda.gov/api-guide/
- **Registration:** https://fdc.nal.usda.gov/api-key-signup.html

### Authentication
- API key required (free registration)
- Rate limit: 1,000 requests per day for free tier

### Endpoints Used

1. **Food Search** `/foods/search`
   - Search foods by name, description, or keyword
   - Returns food IDs and basic information
   - Max 1,000 results per request

2. **Food Details** `/food/{fdcId}`
   - Retrieve detailed nutrition data for a specific food
   - Includes all available nutrients
   - Measurement basis and portion information

### Data Quality

**Strengths:**
- Public domain - free to use commercially
- Regularly updated
- Comprehensive nutrient coverage
- Multiple data sources (foundation, SR Legacy, Branded Foods)

**Limitations:**
- Some foods lack complete nutrient profiles
- Limited international food coverage
- Branded foods may have incomplete data

### Integration Implementation
- Primary provider when API key available
- Automatic fallback to other providers
- Data cached to minimize API calls
- Full attribution preserved

### Sample Response
```json
{
  "fdcId": 173944,
  "description": "Rice, brown, long-grain, raw",
  "dataType": "Foundation",
  "foodNutrients": [
    {
      "nutrientName": "Energy",
      "amount": 355,
      "unitName": "kcal",
      "nutrient.number": "208"
    },
    // More nutrients...
  ]
}
```

## Edamam Food Database (Secondary/Optional)

### Overview
Edamam provides a commercial food database with extensive branded food data, restaurant menus, and recipe information.

### API Details
- **Base URL:** `https://api.edamam.com`
- **Documentation:** https://developer.edamam.com/food-database-api-docs
- **Pricing:** Tiered subscription plans

### Authentication
- Requires `app_id` and `app_key`
- Rate limits depend on subscription tier

### Endpoints Used

1. **Food Parser** `/api/food-database/v2/parser`
   - Parse food names and ingredients
   - Return standardized food data
   - Handle portion size estimation

2. **Food Search** `/api/food-database/v2/search`
   - Search by name or ingredient
   - Filter by food group
   - Return branded and generic foods

### Data Quality

**Strengths:**
- Extensive branded food database
- Better restaurant/menu food coverage
- Strong portion size estimation
- Multi-language support

**Limitations:**
- Commercial license required
- Cost increases with volume
- Some data may be less detailed than USDA

### Integration Implementation
- Fallback provider when USDA lacks data
- Requires valid subscription credentials
- Used for branded food items

### License Requirements
Edamam database is provided under license agreement. Required license attributes:
- Non-commercial use: Free tier available
- Commercial use: Paid subscription
- Redistribution: Prohibited

## Indian Food Composition Data

### Overview
The Indian food composition database requires special handling due to licensing restrictions. ICMR-NIN IFCT data and other Indian food composition tables must be used with proper permission.

### License Requirements

**IMPORTANT:** DO NOT use ICMR-NIN IFCT data without written permission.

Before using any Indian food composition dataset:
1. Obtain written permission from the data provider
2. Document the license terms
3. Include attribution in the application
4. Respect any usage restrictions

### Integration Architecture

The `indian_food.py` provider is designed for import-ready architecture:

1. **Data Import Layer**
   - Load licensed datasets into memory or database
   - Validate license compliance before import
   - Maintain source attribution

2. **Normalization Layer**
   - Convert to standard nutrient units (per 100g)
   - Map nutrient names to standard taxonomy
   - Handle Indian-specific serving sizes

3. **Query Layer**
   - Search by Indian food names
   - Return normalized nutrition data
   - Include cultural preparation methods

### Common Indian Food Categories

The provider handles these categories:

| Category | Examples |
|----------|----------|
| Rice variants | Basmati, Sona Masoori, Kewra |
| Millets | Jawar, Bajra, Ragi, Amaranth |
| Wheat products | Atta, Semolina, Bread |
| Pulses | Dal (masoor, moong, chana), Rajma |
| Vegetables | Spinach, Okra, Bottle Gourd |
| Fruits | Mango, Banana, Guava |
| Dairy | Milk, Yogurt, Paneer, Ghee |
| Nuts & Seeds | Almonds, Cashews, Peanuts, Sesame |
| Spices | Turmeric, Cumin, Coriander, Red Chili |
| Oil & Ghee | Mustard, Coconut, Groundnut |
| Traditional dishes | Dal Dal, Khichdi, Poha, Upma |

### Sample Data Structure
```python
{
    "name": "Basmati Rice (Cooked)",
    "category": "grains",
    "nutrients": [
        {"name": "Energy", "amount": 130, "unit": "kcal"},
        {"name": "Protein", "amount": 2.6, "unit": "g"},
        {"name": "Carbohydrate", "amount": 28, "unit": "g"},
        {"name": "Sugar", "amount": 0.2, "unit": "g"},
        {"name": "Fiber", "amount": 0.4, "unit": "g"},
        {"name": "Fat", "amount": 0.2, "unit": "g"},
    ],
    "preparation_notes": "Cooked with water, no salt or oil added"
}
```

## Data Normalization

### Unit Standardization

All nutrition providers return data in various units. The normalization layer converts to standard units:

| Input Unit | Standard Unit | Conversion Factor |
|------------|---------------|-------------------|
| calories | kcal | 1 (direct) |
| grams | g | 1 (direct) |
| milligrams | mg | 1 (direct) |
| micrograms | μg | 1 (direct) |
| ounces | g | × 28.35 |
| pounds | g | × 453.59 |
| teaspoons | g | varies by food |
| tablespoons | g | varies by food |

### Nutrient Name Mapping

Standardized nutrient names from all providers:

```python
NUTRIENT_MAPPING = {
    # Energy
    "energy": ["energy", "calories", "kcal", "kcal"],
    # Protein
    "protein": ["protein", "proteins", "pr"],
    # Carbohydrates
    "carbohydrates": ["carbohydrates", "carbs", "carb", "CHO"],
    # Sugars
    "sugar": ["sugar", "sugars", "total sugar"],
    # Fat
    "fat": ["fat", "total fat", "lipid"],
    # Saturated Fat
    "saturated_fat": ["sat fat", "saturated fat"],
    # Fiber
    "fiber": ["fiber", "dietary fiber", "fib"],
    # Water
    "water": ["water"],
    # Protein equivalents
    "protein_equivalent": ["protein equivalent"],
}
```

### Data Provenance Tracking

Every nutrient value includes source metadata:

```python
class FoodItem:
    source: FoodSource  # usda, edamam, indian_dataset
    provider_id: str    # Original database ID
    data_retrieved_date: datetime
    license_info: str
    nutrients: List[Nutrient]

class Nutrient:
    name: str
    amount: float
    unit: str
    source: FoodSource
    provider_id: str
    is_estimated: bool
```

## Confidence Scoring

The system assigns confidence scores to nutrition data:

| Provider | Confidence Score |
|----------|------------------|
| USDA Foundation | 0.95 (research-grade) |
| USDA SR Legacy | 0.90 |
| Edamam (verified) | 0.90 |
| Edamam (estimated) | 0.85 |
| Indian Dataset (licensed) | 0.90 |
| User-entered | 0.70 |

## Caching Strategy

To minimize API calls and improve performance:

1. **Database Cache**
   - Foods stored in `food_items` table
   - TTL: 30 days for USDA data
   - TTL: 7 days for USDA branded foods

2. **Memory Cache**
   - Recently searched foods cached in memory
   - TTL: 1 hour

3. **Rate Limit Protection**
   - Check cache before API call
   - Queue requests if rate limited
   - Return cached data when available

## Data Updates

### USDA Data
- Updated monthly
- New foods added continuously
- Schema changes: minimal

### Edamam Data
- Updated weekly
- New branded foods added weekly
- Schema changes: occasional

### Indian Data
- Updated annually (by license agreement)
- Requires re-import from licensed source

## Quality Assurance

### Nutrient Validation

Before displaying nutrient values:
1. Check for missing nutrients (not zero)
2. Validate reasonableness (within expected ranges)
3. Flag estimated values
4. Cross-reference with similar foods when possible

### Error Handling

**API Unavailable**
- Return cached data if available
- Mark as "data may be outdated"
- Log error for monitoring

**Rate Limited**
- Implement exponential backoff
- Queue requests for retry
- Return cached data

**Invalid Response**
- Validate JSON schema
- Check required fields
- Log malformed responses

## Compliance Notes

### FDA Requirements
- No medical claims in food data
- Values as "estimated" when not measured
- Source attribution maintained

### Indian Regulations
- Data localization: All Indian data stored in India
- License compliance: Track and display
- User consent: Required for health data processing

### GDPR/DPDP
- Data minimization: Only necessary nutrients stored
- Right to erasure: Delete all nutrition data on request
- Data portability: Export functionality provided