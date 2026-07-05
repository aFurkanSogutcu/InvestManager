import { Typography } from '@mui/material'
import { AnalysisPage } from '../pages/AnalysisPage'
import { CompanyPage } from '../pages/CompanyPage'
import { DashboardPage } from '../pages/DashboardPage'
import { MarketsPage } from '../pages/MarketsPage'
import { ProfilePage } from '../pages/ProfilePage'
import { RecommendationsPage } from '../pages/RecommendationsPage'
import { NewsFeed } from '../components/NewsFeed'

export function AppRouter(){
  const path=location.pathname
  if(path==='/markets'||path==='/sectors')return <MarketsPage/>
  if(path==='/recommendations')return <RecommendationsPage/>
  if(path==='/analysis')return <AnalysisPage/>
  if(path==='/news')return <><Typography variant="h4">Piyasa haberleri</Typography><Typography color="text.secondary" mb={3}>Türkçe ekonomi kaynaklarından güncel gelişmeler.</Typography><NewsFeed limit={24} expanded/></>
  if(path==='/profile')return <ProfilePage/>
  const company=path.match(/^\/stocks\/([^/]+)/)
  if(company)return <CompanyPage symbol={company[1]}/>
  return <DashboardPage/>
}
