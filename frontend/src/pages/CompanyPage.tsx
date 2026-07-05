import { useEffect, useMemo, useState } from 'react'
import { Box, Button, Typography } from '@mui/material'
import { api } from '../services/api'
import { profileStore } from '../store/profile'
import { useSettings, type Currency } from '../store/settings'
import { CompanyHeader } from '../components/company/CompanyHeader'
import { FinancialMetrics } from '../components/company/FinancialMetrics'
import { PriceChart } from '../components/company/PriceChart'
import type { Quote } from '../types'

const periodNames:Record<string,string>={"1gun":"Günlük","1hafta":"Haftalık","1ay":"Aylık","3ay":"3 Aylık","1yil":"Yıllık","5yil":"5 Yıllık","tum":"Tüm Zamanlar"}

export function CompanyPage({symbol}:{symbol:string}){
  const {formatMoney,convert,currency,mode}=useSettings()
  const [company,setCompany]=useState<Quote|null>(null),[period,setPeriod]=useState('1ay'),[points,setPoints]=useState<{time:number;value:number}[]>([]),[hover,setHover]=useState<{time:number;value:number}|null>(null),[favorites,setFavorites]=useState(profileStore.read('favorites'))
  useEffect(()=>{api.company(symbol).then(setCompany)},[symbol])
  useEffect(()=>{setPoints([]);api.history(symbol,period).then(data=>setPoints(data.points||[]))},[symbol,period])
  const chart=useMemo(()=>points.map(point=>({...point,value:convert(point.value,company?.currency as Currency)||point.value})),[points,company,currency])
  if(!company)return <Typography>Şirket verileri yükleniyor…</Typography>
  const first=chart[0]?.value||0,last=chart.at(-1)?.value||0,change=first?(last/first-1)*100:0,delta=last-first,positive=change>=0
  const xLabel=(value:number)=>period==='1gun'?new Date(value*1000).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit'}):['5yil','tum'].includes(period)?new Date(value*1000).toLocaleDateString('tr-TR',{month:'short',year:'numeric'}):new Date(value*1000).toLocaleDateString('tr-TR',{day:'2-digit',month:'short'})
  const yLabel=(value:number)=>value.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})
  const tooltip=({active,payload}:{active?:boolean,payload?:any[]})=>active&&payload?.length?<Box sx={{bgcolor:'background.paper',color:'text.primary',border:'1px solid',borderColor:'divider',borderRadius:2,p:1.5,boxShadow:8}}><Typography fontWeight={800}>{formatMoney(payload[0].value,currency,false)}</Typography><Typography variant="caption" color="text.secondary">{new Date(payload[0].payload.time*1000).toLocaleString('tr-TR')}</Typography></Box>:null
  const metrics:[string,string][]=[['Piyasa değeri',formatMoney(company.market_cap,company.currency as Currency)],['Yıllık satışlar',formatMoney(company.revenue,company.currency as Currency)],['Net kâr',formatMoney(company.net_income,company.currency as Currency)],['F/K',company.pe_ratio?.toFixed(2)||'—'],['PD/DD',company.pb_ratio?.toFixed(2)||'—'],['Özkaynak kârlılığı',company.roe==null?'—':`%${company.roe.toFixed(2)}`],['Borç / Özkaynak',company.debt_to_equity?.toFixed(2)||'—'],['Günlük hacim',company.volume.toLocaleString('tr-TR')],['Günlük değişim',`${company.change_percent>=0?'+':''}%${company.change_percent.toFixed(2)}`]]
  return <><Button onClick={()=>history.back()} sx={{mb:2}}>← Geri</Button><CompanyHeader company={company} currentPrice={formatMoney(company.price,company.currency as Currency,false)} periodLabel={periodNames[period]} periodChange={change} periodDelta={`${delta>=0?'+':''}${formatMoney(delta,currency,false)}`} isFavorite={favorites.includes(company.symbol)} onFavorite={()=>setFavorites(profileStore.toggle('favorites',company.symbol))}/><PriceChart period={period} setPeriod={setPeriod} chart={chart} hover={hover} setHover={setHover} positive={positive} mode={mode} xLabel={xLabel} yLabel={yLabel} tooltip={tooltip}/><FinancialMetrics cards={metrics}/></>
}
