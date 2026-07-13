import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Receipt as ReceiptIcon, CreditCard } from 'lucide-react'
import { receiptService } from '@/services/api'
import { PageHeader, EmptyState } from '@/components/shared/PageHeader'
import { FileDropzone } from '@/components/shared/FileDropzone'
import { Card, Skeleton } from '@/components/ui/Card'
import { ProcessingStatusBadge, Badge } from '@/components/ui/Badge'
import { formatCurrency, formatDate } from '@/lib/utils'

export function ReceiptsPage() {
  const queryClient = useQueryClient()
  const { data: receipts = [], isLoading } = useQuery({ queryKey: ['receipts'], queryFn: receiptService.getReceipts })

  const uploadMutation = useMutation({
    mutationFn: receiptService.uploadReceipt,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['receipts'] }),
  })

  function handleFiles(files: FileList) {
    Array.from(files).forEach((file) => uploadMutation.mutate(file))
  }

  return (
    <div>
      <PageHeader title="Receipts" description="Upload receipt photos and let AI extract merchant, amount, and category." />

      <Card className="mb-6">
        <FileDropzone accept=".png,.jpg,.jpeg" hint="PNG or JPEG photos of your receipts" onFiles={handleFiles} isBusy={uploadMutation.isPending} />
      </Card>

      {isLoading ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-40 rounded-[var(--radius-card)]" />)}
        </div>
      ) : receipts.length === 0 ? (
        <EmptyState icon={<ReceiptIcon size={22} />} title="No receipts yet" description="Drop a photo above to get started." />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {receipts.map((r) => (
            <Card key={r.id} className="hover:bg-white/[0.055] transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="h-10 w-10 rounded-lg bg-flow-500/10 text-flow-300 flex items-center justify-center">
                  <ReceiptIcon size={17} />
                </div>
                <ProcessingStatusBadge status={r.processingStatus} />
              </div>
              <div className="font-display font-semibold text-mist-100 mb-0.5">{r.merchant}</div>
              <div className="text-xs text-mist-400 mb-3">{formatDate(r.date)}</div>
              <div className="flex items-end justify-between">
                <Badge className="bg-white/[0.06] text-mist-300 border border-white/10">{r.category}</Badge>
                <span className="font-figures text-lg font-semibold text-mist-100">{formatCurrency(r.amount)}</span>
              </div>
              <div className="flex items-center gap-1.5 text-xs text-mist-400 mt-3 pt-3 border-t border-white/[0.06]">
                <CreditCard size={12} /> {r.paymentMethod}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
