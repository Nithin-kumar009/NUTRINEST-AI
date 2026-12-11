/** Core types for NUTRINEST AI frontend */

export interface UserProfile {
  user_id: string;
  full_name: string;
  gender?: Gender;
  age?: number;
  height_cm?: number;
  weight_kg?: number;
  activity_level: ActivityLevel;
  dietary_preference: DietaryPreference;
  meal_frequency: MealFrequency;
  nutrition_goals?: string;
  bmi?: number;
}

export interface ProfileCreate {
  full_name: string;
  gender?: Gender;
  height_cm?: number;
  weight_kg?: number;
  activity_level?: ActivityLevel;
  dietary_preference?: DietaryPreference;
  meal_frequency?: MealFrequency;
  nutrition_goals?: string;
}

export interface ProfileUpdate {
  full_name?: string;
  gender?: Gender;
  height_cm?: number;
  weight_kg?: number;
  activity_level?: ActivityLevel;
  dietary_preference?: DietaryPreference;
  meal_frequency?: MealFrequency;
  nutrition_goals?: string;
}

export interface HealthCondition {
  id: string;
  user_id: string;
  condition_name: string;
  is_active: boolean;
  notes?: string;
}

export interface Allergy {
  id: string;
  user_id: string;
  allergen_name: string;
  severity: "mild" | "moderate" | "severe";
  reaction_notes?: string;
}

export interface DietaryPreferenceRecord {
  id: string;
  user_id: string;
  preference_type: string;
  is_custom: boolean;
  notes?: string;
}

export interface FoodItem {
  id: string;
  name: string;
  description?: string;
  calories?: number;
  protein_g?: number;
  carbs_g?: number;
  fat_g?: number;
  fiber_g?: number;
  source: "usda" | "edamam" | "indian_dataset" | "user_generated";
}

export interface MealItem {
  id: string;
  meal_type: "breakfast" | "mid_morning_snack" | "lunch" | "evening_snack" | "dinner";
  food_name: string;
  portion_grams: number;
  estimated_calories?: number;
  preparation_instructions?: string;
  explanation?: string;
  safety_warnings?: string;
}

export interface MealPlan {
  id: string;
  plan_date: string;
  meals: MealItem[];
  total_calories?: number;
  total_protein_g?: number;
  total_carbs_g?: number;
  total_fat_g?: number;
  generated_by_ai: string;
  confidence_score?: number;
  disclaimer: string;
}

export interface ActivityLog {
  id: string;
  activity_type: string;
  duration_minutes: number;
  intensity: "low" | "moderate" | "high";
  distance_km?: number;
  calories_burned?: number;
  notes?: string;
  activity_date: string;
}

export interface WeightLog {
  id: string;
  weight_kg: number;
  logged_at: string;
  notes?: string;
}

export type Gender = "male" | "female" | "other" | "prefer_not_to_say";
export type ActivityLevel = "sedentary" | "lightly_active" | "moderately_active" | "very_active" | "extremely_active";
export type DietaryPreference = "vegetarian" | "vegan" | "non_vegetarian" | "egg_loving" | "omnivore" | "other";
export type MealFrequency = "one" | "two" | "three" | "four" | "five_six";
export type ActivityType = "cardio" | "strength" | "flexibility" | "balance" | "walking" | "running" | "cycling" | "swimming" | "yoga" | "pilates" | "other";

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
}

export interface AuthContextType {
  user: User | null;
  loading: boolean;
  configError: string | null;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string, fullName: string) => Promise<void>;
  signOut: () => Promise<void>;
}

export interface APIError {
  message: string;
  details?: string;
}