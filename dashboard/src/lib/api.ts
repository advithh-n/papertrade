const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

export function setTokens(access: string, refresh: string) {
  localStorage.setItem("access_token", access);
  localStorage.setItem("refresh_token", refresh);
}

export function clearTokens() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

type FetchOptions = RequestInit & { params?: Record<string, string> };

async function fetchAPI<T>(endpoint: string, options: FetchOptions = {}): Promise<T> {
  const { params, ...init } = options;
  let url = `${API_URL}${endpoint}`;
  if (params) {
    const searchParams = new URLSearchParams(params);
    url += `?${searchParams.toString()}`;
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string>),
  };

  const token = getToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(url, { ...init, headers });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "API error");
  }

  return res.json();
}

export const api = {
  // Auth
  register: (data: { email: string; username: string; password: string; display_name?: string }) =>
    fetchAPI<any>("/auth/register", { method: "POST", body: JSON.stringify(data) }),
  login: (data: { email: string; password: string }) =>
    fetchAPI<any>("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  logout: () => fetchAPI("/auth/logout", { method: "POST" }),
  refresh: () => {
    const refreshToken = localStorage.getItem("refresh_token");
    return fetchAPI<any>("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
  },

  // User
  getProfile: () => fetchAPI<any>("/users/me"),

  // Market
  searchStocks: (q: string) => fetchAPI<any>("/market/search", { params: { q } }),
  getQuote: (ticker: string) => fetchAPI<any>(`/market/quote/${ticker}`),
  getHistory: (ticker: string, period = "1mo", interval = "1d") =>
    fetchAPI<any>(`/market/history/${ticker}`, { params: { period, interval } }),
  getTrending: () => fetchAPI<any>("/market/trending"),

  // Portfolio
  getPortfolio: () => fetchAPI<any>("/portfolios/"),
  getPerformance: () => fetchAPI<any>("/portfolios/performance"),

  // Trading
  placeOrder: (data: {
    ticker: string; side: string; order_type?: string;
    quantity: number; limit_price?: number; stop_price?: number;
    idempotency_key?: string; exchange?: string;
  }) => fetchAPI<any>("/trades/order", { method: "POST", body: JSON.stringify(data) }),
  cancelOrder: (orderId: string) => fetchAPI<any>(`/trades/order/${orderId}`, { method: "DELETE" }),
  getTradeHistory: (limit = 50, offset = 0) =>
    fetchAPI<any>("/trades/history", { params: { limit: String(limit), offset: String(offset) } }),
  getActiveOrders: () => fetchAPI<any>("/trades/active"),

  // Options
  placeOptionsTradeReq: (data: any) => fetchAPI<any>("/options/trade", { method: "POST", body: JSON.stringify(data) }),
  getOptionsTrades: () => fetchAPI<any>("/options/"),

  // Watchlists
  getWatchlists: () => fetchAPI<any>("/watchlists/"),
  createWatchlist: (name: string) =>
    fetchAPI<any>("/watchlists/", { method: "POST", body: JSON.stringify({ name }) }),
  deleteWatchlist: (id: string) => fetchAPI<any>(`/watchlists/${id}`, { method: "DELETE" }),
  addWatchlistItem: (id: string, ticker: string, exchange = "US") =>
    fetchAPI<any>(`/watchlists/${id}/items`, { method: "POST", body: JSON.stringify({ ticker, exchange }) }),
  removeWatchlistItem: (id: string, ticker: string) =>
    fetchAPI<any>(`/watchlists/${id}/items/${ticker}`, { method: "DELETE" }),

  // Gamification
  getXP: () => fetchAPI<any>("/gamification/xp"),
  getAchievements: () => fetchAPI<any>("/gamification/achievements"),
  getChallenges: () => fetchAPI<any>("/gamification/challenges"),
  getLeaderboard: (boardType = "portfolio_return", period = "all_time") =>
    fetchAPI<any>("/gamification/leaderboard", { params: { board_type: boardType, period } }),

  // Learning
  getModules: () => fetchAPI<any>("/learning/modules"),
  getModuleLessons: (module: string) => fetchAPI<any>(`/learning/modules/${module}`),
  getLesson: (id: string) => fetchAPI<any>(`/learning/lessons/${id}`),
  completeLesson: (id: string) => fetchAPI<any>(`/learning/lessons/${id}/complete`, { method: "POST" }),
  getQuiz: (lessonId: string) => fetchAPI<any>(`/learning/quiz/${lessonId}`),
  submitQuiz: (lessonId: string, answers: number[]) =>
    fetchAPI<any>(`/learning/lessons/${lessonId}/quiz`, { method: "POST", body: JSON.stringify({ answers }) }),
  getGlossary: (category?: string) =>
    fetchAPI<any>("/learning/glossary", { params: category ? { category } : {} }),
};
