import { supabase } from "@/context/AuthContext";
import type { UserProfile, ProfileCreate, ProfileUpdate, User, HealthCondition, Allergy } from "@/types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

interface RequestOptions extends RequestInit {
  params?: Record<string, string>;
}

class APIError extends Error {
  constructor(
    message: string,
    public status: number,
    public details?: unknown
  ) {
    super(message);
    this.name = "APIError";
  }
}

async function getAccessToken(): Promise<string | null> {
  if (!supabase) return null;

  const { data: { session } } = await supabase.auth.getSession();
  return session?.access_token ?? null;
}

function buildUrl(path: string, params?: Record<string, string>): string {
  const url = new URL(`${API_BASE_URL}${path}`);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      url.searchParams.append(key, value);
    });
  }
  return url.toString();
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { params, headers: customHeaders, ...init } = options;

  const accessToken = await getAccessToken();

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(customHeaders as Record<string, string>),
  };

  if (accessToken) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${accessToken}`;
  }

  const url = buildUrl(path, params);

  try {
    const response = await fetch(url, {
      ...init,
      headers,
    });

    if (response.status === 401) {
      throw new APIError("Unauthorized - please log in again", 401);
    }

    if (!response.ok) {
      let details: unknown;
      try {
        details = await response.json();
      } catch {
        details = await response.text();
      }

      const message = typeof details === "object" && details && "detail" in details
        ? String(details.detail)
        : `HTTP ${response.status}: ${response.statusText}`;

      throw new APIError(message, response.status, details);
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }

    if (error instanceof TypeError && error.message.includes("fetch")) {
      throw new APIError("Network error - please check your connection", 0);
    }

    throw new APIError(
      error instanceof Error ? error.message : "Unknown error",
      0
    );
  }
}

export const api = {
  get: <T>(path: string, params?: Record<string, string>) =>
    request<T>(path, { method: "GET", params }),

  post: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body) }),

  put: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "PUT", body: JSON.stringify(body) }),

  patch: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "PATCH", body: JSON.stringify(body) }),

  delete: <T>(path: string) =>
    request<T>(path, { method: "DELETE" }),
};

// Health check
export const healthApi = {
  check: () => api.get<{ status: string; environment: string }>("/health"),
};

// Auth API
export const authApi = {
  me: () => api.get<{ id: string; email: string; full_name: string; created_at: string; is_active: boolean }>("/api/auth/me"),
};

// Profile API
export const profileApi = {
  get: () => api.get<UserProfile>("/api/profile/"),

  create: (data: ProfileCreate) => api.post<UserProfile>("/api/profile/", data),

  update: (data: ProfileUpdate) => api.put<UserProfile>("/api/profile/", data),
};

// Health conditions API
export const healthConditionsApi = {
  getConditions: () => api.get<HealthCondition[]>("/api/health/conditions"),

  createCondition: (data: { condition_name: string; is_active?: boolean; notes?: string }) =>
    api.post<{ id: string; user_id: string; condition_name: string; is_active: boolean; notes?: string; created_at: string }>("/api/health/conditions", data),

  deleteCondition: (conditionId: string) => api.delete(`/api/health/conditions/${conditionId}`),

  getAllergies: () => api.get<Allergy[]>("/api/health/allergies"),

  createAllergy: (data: { allergen_name: string; severity?: string; reaction_notes?: string }) =>
    api.post<{ id: string; user_id: string; allergen_name: string; severity: string; reaction_notes?: string; created_at: string }>("/api/health/allergies", data),

  deleteAllergy: (allergyId: string) => api.delete(`/api/health/allergies/${allergyId}`),

  deleteDietaryPreference: (preferenceId: string) => api.delete(`/api/health/dietary-preferences/${preferenceId}`),
};

export { APIError };
export type { RequestOptions };