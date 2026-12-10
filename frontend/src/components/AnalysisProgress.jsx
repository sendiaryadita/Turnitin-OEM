import { memo, useEffect, useState } from 'react'
import { api } from '../api/client'

function friendlyAnalysisStage(stage) {
  const value = String(stage || '').trim()
  const normalized = value.toLowerCase()

  if (!value) return 'Sedang memproses dokumen'
  if (normalized.includes('gagal')) return 'Pemeriksaan gagal'
  if (normalized.includes('selesai')) return 'Pemeriksaan selesai'
  if (normalized.includes('sitasi')) return 'Memeriksa sitasi'
  if (normalized.includes('laporan') || normalized.includes('report')) return 'Menyiapkan laporan'
  if (normalized.includes('cross') || normalized.includes('academic') || normalized.includes('validasi')) {
    return 'Membandingkan bagian dokumen'
  }
  if (normalized.includes('full text') || normalized.includes('fulltext') || normalized.includes('pdf jurnal')) {
    return 'Memeriksa isi sumber akademik'
  }
  if (['embedding', 'bge', 'membandingkan', 'semantik'].some((term) => normalized.includes(term))) {
    return 'Membandingkan isi dokumen dengan sumber akademik'
  }
  if (['openalex', 'literatur', 'sumber akademik', 'mencari sumber'].some((term) => normalized.includes(term))) {
    return 'Mencari sumber akademik'
  }
  if (['dokumen', 'membaca', 'preprocess', 'persiapan'].some((term) => normalized.includes(term))) {
    return 'Membaca dan menyiapkan dokumen'
  }
  return 'Pemeriksaan sedang berlangsung'
}

function progressStep(stage) {
  const value = String(stage || '').toLowerCase()
  if (value.includes('selesai')) return 5
  if (value.includes('laporan') || value.includes('report')) return 4
  if (['cross', 'academic', 'validasi', 'embedding', 'bge', 'membandingkan', 'semantik', 'sitasi'].some((term) => value.includes(term))) return 3
  if (['openalex', 'literatur', 'sumber', 'fulltext', 'full text', 'jurnal'].some((term) => value.includes(term))) return 2
  if (['dokumen', 'membaca', 'preprocess', 'persiapan', 'ekstraksi'].some((term) => value.includes(term))) return 1
  if (value.includes('upload') || value.includes('mengirim')) return 0
  return -1
}

const AnalysisProgress = memo(function AnalysisProgress({ active, completed }) {
  const [progress, setProgress] = useState({ percent: 0, stage: 'Mengirim dokumen', step: 0 })

  useEffect(() => {
    if (!active || completed) return undefined
    let cancelled = false
    let inFlight = false
    let timer

    async function pollProgress() {
      if (cancelled || inFlight || document.visibilityState !== 'visible') return
      inFlight = true
      try {
        const data = await api.listAnalyses({ page: 1, pageSize: 1, status: 'processing' })
        const job = data.results?.[0]
        if (!cancelled && job) {
          const incoming = Number(job.progress_percent)
          const stage = friendlyAnalysisStage(job.progress_stage)
          const step = progressStep(job.progress_stage)
          setProgress((current) => {
            const percent = Number.isFinite(incoming)
              ? Math.max(current.percent, Math.min(incoming, 99))
              : current.percent
            return current.percent === percent && current.stage === stage && current.step === step
              ? current
              : { percent, stage, step }
          })
        }
      } catch {
        // Request analisis utama tetap menangani kesalahan pemeriksaan.
      } finally {
        inFlight = false
        if (!cancelled) timer = window.setTimeout(pollProgress, 2000)
      }
    }

    function handleVisibility() {
      window.clearTimeout(timer)
      pollProgress()
    }

    pollProgress()
    document.addEventListener('visibilitychange', handleVisibility)
    return () => {
      cancelled = true
      window.clearTimeout(timer)
      document.removeEventListener('visibilitychange', handleVisibility)
    }
  }, [active, completed])

  const percent = completed ? 100 : progress.percent
  const steps = ['Unggah', 'Ekstraksi teks', 'Pencarian sumber', 'Analisis kemiripan', 'Penyusunan hasil']
  const activeStep = completed ? steps.length : progress.step
  return (
    <div className="analysis-loading" role="status" aria-live="polite">
      <div className="loading-heading">
        <span className="loading-spinner" aria-hidden="true" />
        <strong>{completed ? 'Analisis selesai' : 'Sedang menganalisis dokumen'}</strong>
        <b className="loading-percentage">{percent}%</b>
      </div>
      <p>{completed ? 'Pemeriksaan selesai' : progress.stage}</p>
      <div className="loading-track" role="progressbar" aria-label="Progres analisis" aria-valuemin={0} aria-valuemax={100} aria-valuenow={percent}>
        <i style={{ transform: `scaleX(${percent / 100})` }} />
      </div>
      <ol className="analysis-steps" aria-label="Tahapan pemeriksaan">
        {steps.map((step, index) => <li className={index < activeStep ? 'is-complete' : index === activeStep ? 'is-current' : ''} key={step} aria-current={index === activeStep ? 'step' : undefined}><span>{index < activeStep ? '✓' : index + 1}</span>{step}</li>)}
      </ol>
      <small>{completed ? 'Pemeriksaan selesai. Baca bukti sebelum menarik kesimpulan.' : 'Pemeriksaan dapat membutuhkan beberapa menit. Anda dapat menunggu di halaman ini.'}</small>
    </div>
  )
})

export default AnalysisProgress
