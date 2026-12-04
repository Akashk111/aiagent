import { DEMO_USER } from "@/config/user";

export interface AuthUser {
  name: string;
  whatsapp_id: string;
  email: string;
  role: string;
  avatar: string;
  initials: string;
}

export interface LoginCredentials {
  identifier: string; // WhatsApp number (primary) or Email
  password: string;
}

export interface AuthResponse {
  token: string;
  user: AuthUser;
}

const TOKEN_STORAGE_KEY = "aetherops_auth_token";
const USER_STORAGE_KEY = "aetherops_auth_user";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredAuth(token: string, user: AuthUser): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    window.localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
  } catch {
    // Ignore storage errors in restricted environments
  }
}

export function getStoredUser(): AuthUser | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(USER_STORAGE_KEY);
    return raw ? (JSON.parse(raw) as AuthUser) : null;
  } catch {
    return null;
  }
}

export function clearStoredAuth(): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    window.localStorage.removeItem(USER_STORAGE_KEY);
  } catch {
    // Ignore storage errors
  }
}

/**
 * Authenticated fetch wrapper that attaches JWT as `Bearer <token>`.
 */
export async function apiFetch<T>(
  url: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    const message =
      (errorBody as { message?: string }).message ||
      `Request failed (${response.status})`;
    throw new Error(message);
  }

  return (await response.json()) as T;
}

/**
 * POST /api/auth/login
 * Falls back to local demo authentication when no backend is mounted at /api/auth/login.
 */
export async function signIn(
  credentials: LoginCredentials
): Promise<AuthResponse> {
  const identifier = credentials.identifier.trim();
  const password = credentials.password;

  if (!identifier || !password) {
    throw new Error("Please enter your WhatsApp number/email and password.");
  }

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        identifier,
        whatsapp_id: identifier.includes("@") ? undefined : identifier,
        email: identifier.includes("@") ? identifier : undefined,
        password,
      }),
    });

    if (res.ok) {
      const data = (await res.json()) as AuthResponse;
      setStoredAuth(data.token, data.user);
      return data;
    }

    if (res.status !== 404) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(
        (errData as { message?: string }).message || "Invalid credentials"
      );
    }
  } catch (err) {
    // Re-throw explicit API auth errors; fall through to demo mode only on 404 / network unavailability
    if (
      err instanceof Error &&
      err.message !== "Failed to fetch" &&
      !err.message.includes("404")
    ) {
      throw err;
    }
  }

  // Demo Mode fallback when backend /api/auth/login is not connected
  if (password.length < 4 || password.toLowerCase() === "invalid") {
    throw new Error("Invalid credentials");
  }

  const demoUser: AuthUser = {
    name: DEMO_USER.fullName,
    whatsapp_id: identifier.includes("@") ? "+91 98450 11223" : identifier,
    email: identifier.includes("@") ? identifier : "prashanth@aetherops.in",
    role: DEMO_USER.role,
    avatar: "",
    initials: DEMO_USER.initials,
  };
  const demoToken = `demo-jwt-${btoa(identifier).slice(0, 16)}-${Date.now()}`;
  setStoredAuth(demoToken, demoUser);
  return { token: demoToken, user: demoUser };
}

/**
 * POST /api/auth/logout
 */
export async function signOut(): Promise<void> {
  const token = getStoredToken();
  try {
    if (token) {
      await fetch("/api/auth/logout", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });
    }
  } catch {
    // Clear local session even if backend endpoint is unavailable
  } finally {
    clearStoredAuth();
  }
}

/**
 * GET /api/auth/me (includes Authorization: Bearer <token>)
 */
export async function getCurrentUser(): Promise<AuthUser | null> {
  const token = getStoredToken();
  if (!token) return null;

  try {
    const res = await fetch("/api/auth/me", {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
    if (res.ok) {
      const user = (await res.json()) as AuthUser;
      setStoredAuth(token, user);
      return user;
    }
    if (res.status === 401) {
      clearStoredAuth();
      return null;
    }
  } catch {
    // Fallback to cached demo user when backend is not mounted
  }

  return getStoredUser();
}
