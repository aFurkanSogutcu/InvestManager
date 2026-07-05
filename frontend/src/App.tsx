import { ErrorBoundary } from './components/ErrorBoundary'
import { AppShell } from './layout/AppShell'
import { AppRouter } from './routes/AppRouter'

export default function App(){
  return <ErrorBoundary><AppShell><AppRouter/></AppShell></ErrorBoundary>
}
