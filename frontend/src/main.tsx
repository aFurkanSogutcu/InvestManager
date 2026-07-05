import ReactDOM from 'react-dom/client'
import App from './App'
import './styles.css'
import { SettingsProvider } from './store/settings'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <SettingsProvider><App /></SettingsProvider>
)
