
import { useState, type FormEvent } from 'react'
import { FlaskConical, Plus, Trash2 } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import Disclaimer from '../components/Disclaimer'
import { ErrorMessage, Loading } from '../components/Status'
import { runPipeline } from '../services/api'
import { useApi } from '../hooks/useApi'
import { saveSessionResult } from '../utils/storage'
import type { PipelineResponse, TargetRequest } from '../types/api'

interface LigandRow {
  name: string
  path: string
  heavyAtoms: number
}

interface TargetRow {
  name: string
  config: TargetRequest
}

export default function Docking() {
  const [ligands, setLigands] = useState<LigandRow[]>([
    { name: '', path: '', heavyAtoms: 0 },
  ])

  const [targets, setTargets] = useState<TargetRow[]>([
    {
      name: '',
      config: {
        receptor: '',
        center: [52.703, 9.864, 10.668],
        box_size: [22, 22, 22],
        confidence_tag: '',
        ligand_heavy_atoms: {},
      },
    },
  ])

  const [exhaustiveness, setExhaustiveness] = useState(8)
  const [seed, setSeed] = useState(2026)

  const pipeline = useApi<PipelineResponse>()

  const submit = async (event: FormEvent) => {
    event.preventDefault()

    const validLigands = ligands.filter(
      (row) => row.name.trim() && row.path.trim() && row.heavyAtoms > 0
    )

    const ligandMap = Object.fromEntries(
      validLigands.map((row) => [row.name.trim(), row.path.trim()])
    )

    const targetMap = Object.fromEntries(
      targets
        .filter((row) => row.name.trim() && row.config.receptor.trim())
        .map((row) => [
          row.name.trim(),
          {
            ...row.config,
            confidence_tag: row.config.confidence_tag.trim(),
            ligand_heavy_atoms: Object.fromEntries(
              validLigands.map((ligand) => [
                ligand.name.trim(),
                ligand.heavyAtoms,
              ])
            ),
          },
        ])
    )

    if (!Object.keys(ligandMap).length || !Object.keys(targetMap).length) {
      pipeline.execute(async () => {
        throw new Error(
          'Provide a ligand name, PDBQT path, heavy-atom count, and at least one target with a receptor path.'
        )
      })
      return
    }

    const result = await pipeline.execute(() =>
      runPipeline({
        ligands: ligandMap,
        targets: targetMap,
        exhaustiveness,
        seed,
      })
    )

    if (result) {
      saveSessionResult('discdocknet.pipeline', result)
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
      <PageHeader
        eyebrow="Molecular docking"
        title="Configure Vina pipeline"
        description="The backend requires receptor and ligand PDBQT paths that exist on the server. Uploading browser files is not supported by the current API."
        icon={FlaskConical}
      />

      <Disclaimer />

      <form onSubmit={submit} className="mt-6 space-y-6">
        {/* Ligands */}
        <section className="card p-5 sm:p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="section-label">Ligands</p>
              <h2 className="mt-1 font-semibold">PDBQT ligand paths</h2>
            </div>

            <button
              type="button"
              className="icon-button"
              onClick={() =>
                setLigands([
                  ...ligands,
                  { name: '', path: '', heavyAtoms: 0 },
                ])
              }
            >
              <Plus size={17} />
            </button>
          </div>

          <div className="mt-4 space-y-3">
            {ligands.map((row, index) => (
              <div
                className="grid gap-3 md:grid-cols-[0.7fr_1fr_0.5fr_auto]"
                key={index}
              >
                <input
                  className="input"
                  placeholder="Ligand name"
                  value={row.name}
                  onChange={(event) =>
                    setLigands(
                      ligands.map((item, i) =>
                        i === index
                          ? { ...item, name: event.target.value }
                          : item
                      )
                    )
                  }
                />

                <input
                  className="input"
                  placeholder="Ligand PDBQT path"
                  value={row.path}
                  onChange={(event) =>
                    setLigands(
                      ligands.map((item, i) =>
                        i === index
                          ? { ...item, path: event.target.value }
                          : item
                      )
                    )
                  }
                />

                <input
                  className="input"
                  type="number"
                  min="1"
                  placeholder="Heavy atoms"
                  value={row.heavyAtoms || ''}
                  onChange={(event) =>
                    setLigands(
                      ligands.map((item, i) =>
                        i === index
                          ? {
                              ...item,
                              heavyAtoms: Number(event.target.value),
                            }
                          : item
                      )
                    )
                  }
                />

                <button
                  type="button"
                  className="icon-button"
                  onClick={() =>
                    setLigands(ligands.filter((_, i) => i !== index))
                  }
                  disabled={ligands.length === 1}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))}
          </div>
        </section>

        {/* Targets */}
        <section className="card p-5 sm:p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="section-label">Targets</p>
              <h2 className="mt-1 font-semibold">
                Receptor configurations
              </h2>
            </div>

            <button
              type="button"
              className="icon-button"
              onClick={() =>
                setTargets([
                  ...targets,
                  {
                    name: '',
                    config: {
                      receptor: '',
                      center: [0, 0, 0],
                      box_size: [20, 20, 20],
                      confidence_tag: '',
                      ligand_heavy_atoms: {},
                    },
                  },
                ])
              }
            >
              <Plus size={17} />
            </button>
          </div>

          <div className="mt-4 space-y-5">
            {targets.map((row, index) => (
              <div
                className="rounded-xl border border-slate-200 p-4"
                key={index}
              >
                <div className="grid gap-3 md:grid-cols-2">
                  <input
                    className="input"
                    placeholder="Target name"
                    value={row.name}
                    onChange={(event) =>
                      setTargets(
                        targets.map((item, i) =>
                          i === index
                            ? { ...item, name: event.target.value }
                            : item
                        )
                      )
                    }
                  />

                  <input
                    className="input"
                    placeholder="Receptor PDBQT path"
                    value={row.config.receptor}
                    onChange={(event) =>
                      setTargets(
                        targets.map((item, i) =>
                          i === index
                            ? {
                                ...item,
                                config: {
                                  ...item.config,
                                  receptor: event.target.value,
                                },
                              }
                            : item
                        )
                      )
                    }
                  />
                </div>

                <div className="mt-3 grid gap-3 md:grid-cols-3">
                  {(['center', 'box_size'] as const).map((field) => (
                    <div key={field}>
                      <p className="mb-2 text-xs font-semibold text-slate-500">
                        {field === 'center'
                          ? 'Box centre (x, y, z)'
                          : 'Box size (x, y, z)'}
                      </p>

                      <div className="grid grid-cols-3 gap-2">
                        {[0, 1, 2].map((axis) => (
                          <input
                            key={axis}
                            className="input px-2"
                            type="number"
                            step="any"
                            value={row.config[field][axis]}
                            onChange={(event) => {
                              const values = [
                                ...row.config[field],
                              ] as [number, number, number]

                              values[axis] = Number(event.target.value)

                              setTargets(
                                targets.map((item, i) =>
                                  i === index
                                    ? {
                                        ...item,
                                        config: {
                                          ...item.config,
                                          [field]: values,
                                        },
                                      }
                                    : item
                                )
                              )
                            }}
                          />
                        ))}
                      </div>
                    </div>
                  ))}

                  <div>
                    <p className="mb-2 text-xs font-semibold text-slate-500">
                      Target confidence tag
                    </p>

                    <input
                      className="input"
                      placeholder="e.g. Experimental structure (PDB 2OW9)"
                      value={row.config.confidence_tag}
                      onChange={(event) =>
                        setTargets(
                          targets.map((item, i) =>
                            i === index
                              ? {
                                  ...item,
                                  config: {
                                    ...item.config,
                                    confidence_tag: event.target.value,
                                  },
                                }
                              : item
                          )
                        )
                      }
                    />
                  </div>
                </div>

                <button
                  type="button"
                  className="mt-3 text-xs font-medium text-red-600"
                  onClick={() =>
                    setTargets(targets.filter((_, i) => i !== index))
                  }
                  disabled={targets.length === 1}
                >
                  Remove target
                </button>
              </div>
            ))}
          </div>
        </section>

        {/* Docking parameters */}
        <section className="card p-5 sm:p-6">
          <p className="section-label">Docking parameters</p>

          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="field">
              <span>Exhaustiveness</span>
              <input
                className="input"
                type="number"
                min="1"
                value={exhaustiveness}
                onChange={(event) =>
                  setExhaustiveness(Number(event.target.value))
                }
              />
            </label>

            <label className="field">
              <span>Random seed</span>
              <input
                className="input"
                type="number"
                value={seed}
                onChange={(event) =>
                  setSeed(Number(event.target.value))
                }
              />
            </label>
          </div>
        </section>

        {/* Run pipeline */}
        <div className="flex flex-wrap items-center gap-3">
          <button
            type="submit"
            className="button-primary"
            disabled={pipeline.loading}
          >
            {pipeline.loading ? 'Running...' : 'Run docking pipeline'}
          </button>

          <span className="text-xs text-slate-500">
            Actual Vina execution; no simulated results.
          </span>
        </div>

        {pipeline.loading && (
          <Loading label="Running molecular docking..." />
        )}

        <ErrorMessage message={pipeline.error} />
      </form>
    </div>
  )
}
