import { create } from "zustand";
import { api, setTokens, clearTokens } from "@/lib/api";

interface User {
  id: string;
  email: string;
  username: string;
  display_name: string;
  xp: number;
  level: number;
  level_name: string;
  level_progress: number;
  xp_for_next_level: number;
  streak_days: number;
}

interface AuthStore {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  fetchProfile: () => Promise<void>;
}

export const useAuthStore = create<AuthStore>((set) => ({
  user: null,
  isLoading: true,

  login: async (email, password) => {
    const result = await api.login({ email, password });
    setTokens(result.access_token, result.refresh_token);
    const profile = await api.getProfile();
    set({ user: profile, isLoading: false });
  },

  register: async (email, username, password) => {
    const result = await api.register({ email, username, password });
    setTokens(result.access_token, result.refresh_token);
    const profile = await api.getProfile();
    set({ user: profile, isLoading: false });
  },

  logout: async () => {
    try { await api.logout(); } catch {}
    clearTokens();
    set({ user: null });
  },

  fetchProfile: async () => {
    try {
      const profile = await api.getProfile();
      set({ user: profile, isLoading: false });
    } catch {
      clearTokens();
      set({ user: null, isLoading: false });
    }
  },
}));
