export interface HealthResponse {
  status: string
  disclaimer: string
}

export interface LigandEfficiencyRequest {
  binding_affinity_kcal_mol: number
  heavy_atom_count: number
}

export interface LigandEfficiencyResponse {
  ligand_efficiency: number
  disclaimer: string
}

export interface ConsensusRequest {
  scores_by_target: Record<string, Record<string, number>>
}

export interface ConsensusTargetResult {
  [ligand: string]: {
    score: number
    rank: number
  }
}

export interface ConsensusResult {
  targets: Record<string, ConsensusTargetResult>
  consensus: Array<{
    ligand: string
    mean_rank: number
    target_count: number
  }>
}

export interface ConsensusResponse {
  result: ConsensusResult
  disclaimer: string
}

export interface StringRequest {
  identifiers: string[]
  species: number
  required_score: number
  mcc_limit: number | null
}

export interface HubResult {
  gene: string
  mcc: number
}

export interface StringResponse {
  node_count: number
  edge_count: number
  hubs: HubResult[]
}

export interface TargetRequest {
  receptor: string
  center: [number, number, number]
  box_size: [number, number, number]
  confidence_tag: string
  ligand_heavy_atoms: Record<string, number>
}

export interface PipelineRequest {
  ligands: Record<string, string>
  targets: Record<string, TargetRequest>
  exhaustiveness: number
  seed: number
}

export interface DockingPose {
  rank: number
  affinity_kcal_mol: number
  rmsd_lb: number
  rmsd_ub: number
  model_dependent: boolean
}

export interface PipelineLigandResult {
  poses: DockingPose[]
  best_affinity_kcal_mol: number
  ligand_efficiency: number | null
  target_confidence: string
}

export interface PipelineResponse {
  targets: Record<string, Record<string, PipelineLigandResult>>
  consensus: ConsensusResult
  disclaimer: string
}
