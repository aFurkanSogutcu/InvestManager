import type { ReactNode } from 'react'
import { Box, Stack, Typography } from '@mui/material'
export function PageHeader({title,description,actions}:{title:string;description?:string;actions?:ReactNode}){return <Stack direction={{xs:'column',md:'row'}} justifyContent="space-between" alignItems={{xs:'flex-start',md:'center'}} spacing={2} mb={3}><Box><Typography variant="h4">{title}</Typography>{description&&<Typography color="text.secondary">{description}</Typography>}</Box>{actions}</Stack>}
