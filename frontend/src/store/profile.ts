const USER_KEY = 'investmanager:guest'
export type ProfileList = 'favorites' | 'owned'
export const profileStore = {
  read(key: ProfileList): string[] {
    try { return JSON.parse(localStorage.getItem(`${USER_KEY}:${key}`) || '[]') } catch { return [] }
  },
  write(key: ProfileList, value: string[]) { localStorage.setItem(`${USER_KEY}:${key}`, JSON.stringify(value)) },
  toggle(key: ProfileList, symbol: string) {
    const current = this.read(key)
    const next = current.includes(symbol) ? current.filter(x => x !== symbol) : [...current, symbol]
    this.write(key, next); return next
  },
}
