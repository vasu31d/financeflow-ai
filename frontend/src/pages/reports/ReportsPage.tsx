import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { FileBarChart, Plus, Download, Loader2 } from 'lucide-react'
import { reportService } from '@/services/api'
import { PageHeader, EmptyState } from '@/components/shared/PageHeader'
import { Card, Skeleton } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input, Label } from '@/components/ui/Input'
import { Dialog } from '@/components/ui/Dialog'
import { formatDate } from '@/lib/utils'

export function ReportsPage() {
  const queryClient = useQueryClient()
  const [dialogOpen, setDialogOpen] = useState(false)
  const [title, setTitle] = useState('')
  const [periodStart, setPeriodStart] = useState('')
  const [periodEnd, setPeriodEnd] = useState('')

  const { data: reports = [], isLoading } = useQuery({ queryKey: ['reports'], queryFn: reportService.getReports })

  const generateMutation = useMutation({
    mutationFn: () => reportService.generateReport(title, periodStart, periodEnd),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] })
      setDialogOpen(false)
      setTitle('')
      setPeriodStart('')
      setPeriodEnd('')
    },
  })

  function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (!title || !periodStart || !periodEnd) return
    generateMutation.mutate()
  }

  return (
    <div>
      <PageHeader
        title="Reports"
        description="Generate downloadable summaries with charts, breakdowns, and recommendations."
        actions={<Button onClick={() => setDialogOpen(true)}><Plus size={15} /> Generate report</Button>}
      />

      {isLoading ? (
        <div className="space-y-2">{Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-16 rounded-xl" />)}</div>
      ) : reports.length === 0 ? (
        <EmptyState
          icon={<FileBarChart size={22} />}
          title="No reports yet"
          description="Generate your first monthly financial summary."
          action={<Button onClick={() => setDialogOpen(true)}><Plus size={15} /> Generate report</Button>}
        />
      ) : (
        <div className="grid gap-3">
          {reports.map((r) => (
            <Card key={r.id} className="flex items-center justify-between hover:bg-white/[0.055] transition-colors">
              <div className="flex items-center gap-4">
                <div className="h-11 w-11 rounded-xl bg-signal-500/10 text-signal-300 flex items-center justify-center shrink-0">
                  <FileBarChart size={19} />
                </div>
                <div>
                  <div className="font-medium text-mist-100">{r.title}</div>
                  <div className="text-xs text-mist-400 mt-0.5">
                    {formatDate(r.periodStart)} – {formatDate(r.periodEnd)}
                    {r.status === 'ready' && ` · ${(r.fileSizeKb / 1024).toFixed(1)} MB`}
                  </div>
                </div>
              </div>
              {r.status === 'generating' ? (
                <span className="flex items-center gap-1.5 text-xs text-signal-300">
                  <Loader2 size={13} className="animate-spin" /> Generating…
                </span>
              ) : (
                <Button size="sm" variant="secondary" onClick={() => reportService.downloadReportPdf()}>
                  <Download size={14} /> Download PDF
                </Button>
              )}
            </Card>
          ))}
        </div>
      )}

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} title="Generate a new report">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="title">Report title</Label>
            <Input id="title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="July 2026 Financial Summary" required />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <Label htmlFor="start">Period start</Label>
              <Input id="start" type="date" value={periodStart} onChange={(e) => setPeriodStart(e.target.value)} required />
            </div>
            <div>
              <Label htmlFor="end">Period end</Label>
              <Input id="end" type="date" value={periodEnd} onChange={(e) => setPeriodEnd(e.target.value)} required />
            </div>
          </div>
          <Button type="submit" className="w-full" disabled={generateMutation.isPending}>
            {generateMutation.isPending ? 'Generating…' : 'Generate report'}
          </Button>
        </form>
      </Dialog>
    </div>
  )
}
