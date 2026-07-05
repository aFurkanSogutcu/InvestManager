import { Component, type ErrorInfo, type ReactNode } from 'react'
import { Alert, Button, Stack } from '@mui/material'
export class ErrorBoundary extends Component<{children:ReactNode},{failed:boolean}> {
  state={failed:false}
  static getDerivedStateFromError(){return {failed:true}}
  componentDidCatch(error:Error, info:ErrorInfo){console.error(error,info)}
  render(){return this.state.failed?<Stack p={5} spacing={2}><Alert severity="error">Ekran yüklenirken bir hata oluştu. Veriler korunuyor.</Alert><Button variant="contained" onClick={()=>location.reload()}>Tekrar dene</Button></Stack>:this.props.children}
}
