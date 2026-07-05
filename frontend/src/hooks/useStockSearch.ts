import { useEffect, useState } from 'react'
import { api } from '../services/api'

export function useStockSearch(delay=250){
  const [query,setQuery]=useState(''),[options,setOptions]=useState<any[]>([])
  useEffect(()=>{
    let active=true
    if(query.trim().length<2){setOptions([]);return()=>{active=false}}
    const timer=setTimeout(()=>api.search(query).then(rows=>active&&setOptions(rows)),delay)
    return()=>{active=false;clearTimeout(timer)}
  },[query,delay])
  return {query,setQuery,options,setOptions}
}
