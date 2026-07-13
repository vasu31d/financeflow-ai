import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { FileText, AlertTriangle, Download } from 'lucide-react'
import { invoiceService } from '@/services/api'
import { PageHeader } from '@/components/shared/PageHeader'
import { EmptyState } from '@/components/shared/PageHeader'
import { FileDropzone } from '@/components/shared/FileDropzone'
import { Card, Skeleton } from '@/components/ui/Card'
import { PaymentStatusBadge, ProcessingStatusBadge, Badge } from '@/components/ui/Badge'
import { Dialog } from '@/components/ui/Dialog'
import { Button } from '@/components/ui/Button'
import { formatCurrency, formatDate } from '@/lib/utils'
import type { Invoice } from '@/types'

export function InvoicesPage() {
  const queryClient = useQueryClient()
  const [selected, setSelected] = useState<Invoice | null>(null)

  const { data: invoices = [], isLoading } = useQuery({ queryKey: ['invoices'], queryFn: invoiceService.getInvoices })

  const uploadMutation = useMutation({
    mutationFn: invoiceService.uploadInvoice,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['invoices'] }),
  })

  function handleFiles(files: FileList) {
    Array.from(files).forEach((file) => uploadMutation.mutate(file))
  }

  return (
    <div>
      <PageHeader
        title="Invoices"
        description="Upload invoices for automatic extraction, categorization, and duplicate detection."
      />

      <Card className="mb-6">
        <FileDropzone
          accept=".pdf,.png,.jpg,.jpeg"
          hint="PDF, PNG, or JPEG — up to 10MB each"
          onFiles={handleFiles}
          isBusy={uploadMutation.isPending}
        />
      </Card>

      {isLoading ? (
        <div className="space-y-2">
          {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-14 rounded-xl" />)}
        </div>
      ) : invoices.length === 0 ? (
        <EmptyState
          icon={<FileText size={22} />}
          title="No invoices yet"
          description="Upload your first invoice above and FinanceFlow will extract the details automatically."
        />
      ) : (
        <Card className="p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-mist-400 uppercase tracking-wide border-b border-white/[0.06]">
                  <th className="px-4 py-3 font-medium">Vendor</th>
                  <th className="px-4 py-3 font-medium">Invoice #</th>
                  <th className="px-4 py-3 font-medium">Date</th>
                  <th className="px-4 py-3 font-medium">Due</th>
                  <th className="px-4 py-3 font-medium text-right">Total</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium">Processing</th>
                </tr>
              </thead>
              <tbody>
                {invoices.map((inv) => (
                  <tr
                    key={inv.id}
                    onClick={() => setSelected(inv)}
                    className="border-b border-white/[0.04] last:border-0 hover:bg-white/[0.03] cursor-pointer transition-colors"
                  >
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-mist-100">{inv.vendorName}</span>
                        {inv.isDuplicateOf && (
                          <Badge className="bg-ember-500/15 text-ember-400 border border-ember-500/25">
                            <AlertTriangle size={10} /> Possible duplicate
                          </Badge>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3 font-figures text-mist-300">{inv.invoiceNumber}</td>
                    <td className="px-4 py-3 text-mist-400">{formatDate(inv.invoiceDate)}</td>
                    <td className="px-4 py-3 text-mist-400">{formatDate(inv.dueDate)}</td>
                    <td className="px-4 py-3 text-right font-figures text-mist-100">{formatCurrency(inv.total, inv.currency)}</td>
                    <td className="px-4 py-3"><PaymentStatusBadge status={inv.status} /></td>
                    <td className="px-4 py-3"><ProcessingStatusBadge status={inv.processingStatus} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      <Dialog open={!!selected} onClose={() => setSelected(null)} title={selected?.invoiceNumber}>
        {selected && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="font-display font-semibold text-mist-100">{selected.vendorName}</div>
                <div className="text-xs text-mist-400">{selected.fileName}</div>
              </div>
              <PaymentStatusBadge status={selected.status} />
            </div>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div><div className="text-xs text-mist-400 mb-0.5">Invoice date</div>{formatDate(selected.invoiceDate)}</div>
              <div><div className="text-xs text-mist-400 mb-0.5">Due date</div>{formatDate(selected.dueDate)}</div>
              <div><div className="text-xs text-mist-400 mb-0.5">Category</div>{selected.category}</div>
              <div><div className="text-xs text-mist-400 mb-0.5">Tax</div><span className="font-figures">{formatCurrency(selected.tax)}</span></div>
            </div>
            <div className="border-t border-white/[0.08] pt-3">
              <div className="text-xs text-mist-400 mb-2">Line items</div>
              {selected.items.map((item) => (
                <div key={item.id} className="flex items-center justify-between text-sm py-1.5">
                  <span className="text-mist-200">{item.description} × {item.quantity}</span>
                  <span className="font-figures text-mist-100">{formatCurrency(item.total)}</span>
                </div>
              ))}
              <div className="flex items-center justify-between text-sm font-semibold pt-2 mt-1 border-t border-white/[0.08]">
                <span>Total</span>
                <span className="font-figures text-flow-300">{formatCurrency(selected.total, selected.currency)}</span>
              </div>
            </div>
            <Button variant="secondary" className="w-full">
              <Download size={15} /> Download original file
            </Button>
          </div>
        )}
      </Dialog>
    </div>
  )
}
