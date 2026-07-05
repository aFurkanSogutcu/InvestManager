import { AccountCircleRounded, AutoGraphRounded, DashboardRounded, NewspaperRounded, ShowChartRounded, TipsAndUpdatesRounded } from '@mui/icons-material'
export const NAVIGATION=[
  {path:'/',label:'Genel Bakış',icon:<DashboardRounded/>},
  {path:'/markets',label:'Piyasalar & Sektörler',icon:<AutoGraphRounded/>},
  {path:'/recommendations',label:'Tavsiyeler',icon:<TipsAndUpdatesRounded/>},
  {path:'/analysis',label:'Analiz',icon:<ShowChartRounded/>},
  {path:'/news',label:'Haberler',icon:<NewspaperRounded/>},
  {path:'/profile',label:'Profilim',icon:<AccountCircleRounded/>},
] as const
