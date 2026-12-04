"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  type AuthUser,
  type LoginCredentials,
  clearStoredAuth,
  getCurrentUser,
  getStoredToken,
  getStoredUser,
  signIn,
  signOut,
} from "@/lib/api";

interface AuthContextValue {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: AuthUser | null;
  token: string | null;
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    let active = true;

    async function hydrateSession() {
      const storedToken = getStoredToken();
      if (!storedToken) {
        if (active) setIsLoading(false);
        return;
      }

      // Immediately hydrate cached user for instant UI, then verify via getCurrentUser()
      const cachedUser = getStoredUser();
      if (active && cachedUser) {
        setToken(storedToken);
        setUser(cachedUser);
      }

      const verifiedUser = await getCurrentUser();
      if (!active) return;

      if (verifiedUser) {
        setToken(storedToken);
        setUser(verifiedUser);
      } else {
        clearStoredAuth();
        setToken(null);
        setUser(null);
      }
      setIsLoading(false);
    }

    hydrateSession();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (credentials: LoginCredentials) => {
    const res = await signIn(credentials);
    setToken(res.token);
    setUser(res.user);
  }, []);

  const logout = useCallback(async () => {
    await signOut();
    setToken(null);
    setUser(null);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      isAuthenticated: Boolean(token && user),
      isLoading,
      user,
      token,
      login,
      logout,
    }),
    [token, user, isLoading, login, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
