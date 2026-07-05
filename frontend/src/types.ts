export type Signal = 'AL' | 'TUT' | 'SAT'

export interface Quote {
  symbol: string; name: string; price: number; change_percent: number
  currency: string; volume: number; sparkline: number[]
  market_cap?:number; pe_ratio?:number; week_change?:number; month_change?:number; sector?:string
  pb_ratio?:number; revenue?:number; net_income?:number; roe?:number; debt_to_equity?:number
  indices?:string[]
  logo_url?:string
}
export interface Analysis {
  symbol: string; score: number; signal: Signal; risk: string
  reasons: string[]; metrics: Record<string, number>
}
export interface WatchlistItem { quote: Quote; analysis: Analysis }
export interface Ipo {
  company: string; symbol: string; status: string; offer_price: number
  date: string; score: number; sector: string; notes: string[]
  shares_offered?: number; offer_size?: number; investors?: number; source_url?: string
}
export interface MarketStat { label: string; value: string; change: number }
export interface DashboardData {
  watchlist: WatchlistItem[]; ipos: Ipo[]; market_stats: MarketStat[]; weekly_highlights: WatchlistItem[]; updated_at: string
}
export interface NewsItem { id:string; title:string; publisher:string; url:string; published_at:number; thumbnail?:string; logo_url?:string; summary?:string }
