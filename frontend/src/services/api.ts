import type { DashboardData, NewsItem, Quote } from '../types'

const emptyDashboard: DashboardData = { watchlist: [], ipos: [], market_stats: [], weekly_highlights: [], updated_at: '' }

async function get<T>(url: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(url)
    if (!response.ok) throw new Error(`${response.status}`)
    return await response.json() as T
  } catch (error) {
    console.error(`API request failed: ${url}`, error)
    return fallback
  }
}

const pending = new Map<string, Promise<unknown>>()
function deduped<T>(url: string, fallback: T): Promise<T> {
  if (!pending.has(url)) pending.set(url, get(url, fallback).finally(() => setTimeout(() => pending.delete(url), 1000)))
  return pending.get(url) as Promise<T>
}

export const api = {
  dashboard: () => deduped('/api/dashboard', emptyDashboard),
  news: (limit = 8) => get<NewsItem[]>(`/api/news?limit=${limit}`, []),
  search: (query: string) => get<any[]>(`/api/search?q=${encodeURIComponent(query)}`, []),
  market: (market: string, sector = 'Tümü', offset = 0, limit = 25, sort = 'market_cap', order = 'desc') =>
    deduped<{ items: Quote[]; total: number }>(`/api/markets/${market}?sector=${encodeURIComponent(sector)}&offset=${offset}&limit=${limit}&sort_by=${sort}&order=${order}`, { items: [], total: 0 }),
  weekly: () => deduped<{winners:Quote[];losers:Quote[]}>('/api/highlights/weekly', { winners: [], losers: [] }),
  sectors: (market: string) => deduped<string[]>(`/api/market-sectors/${market}`, []),
  company: (symbol: string) => get<Quote | null>(`/api/companies/${symbol}`, null),
  history: (symbol: string, period: string) => get<{points:{time:number;value:number}[]}>(`/api/companies/${symbol}/history?period=${period}`, { points: [] }),
  recommendations: () => get<any>('/api/recommendations?limit=25', { items: [], disclaimer: '' }),
}
