import axios from 'axios'
import type {
  ConsensusRequest,
  ConsensusResponse,
  HealthResponse,
  LigandEfficiencyRequest,
  LigandEfficiencyResponse,
  PipelineRequest,
  PipelineResponse,
  PLIPResponse,
  StringRequest,
  StringResponse,
} from '../types/api'

export const API_BASE_URL =
  import.meta.env.VITE_API_URL?.replace(/\/$/, '') || 'http://127.0.0.1:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 600000,
  headers: { 'Content-Type': 'application/json' },
})

export const getHealth = () =>
  api.get<HealthResponse>('/health').then((response) => response.data)

export const calculateLigandEfficiency = (payload: LigandEfficiencyRequest) =>
  api
    .post<LigandEfficiencyResponse>('/scoring/ligand-efficiency', payload)
    .then((response) => response.data)

export const calculateConsensus = (payload: ConsensusRequest) =>
  api.post<ConsensusResponse>('/scoring/consensus', payload).then((response) => response.data)

export const runStringAnalysis = (payload: StringRequest) =>
  api.post<StringResponse>('/network/string', payload).then((response) => response.data)

export const runPipeline = (payload: PipelineRequest) =>
  api.post<PipelineResponse>('/pipeline/run', payload).then((response) => response.data)
export const getCurcuminMMP13Interactions = () =>
  api
    .get<PLIPResponse>('/interactions/curcumin-mmp13')
    .then((response) => response.data)

