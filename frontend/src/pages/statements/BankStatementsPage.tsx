import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Landmark, ArrowDownLeft, ArrowUpRight, ChevronLeft } from 'lucide-react'
import { statementService } from '@/services/api'
import { PageHeader, EmptyState } from '@/components/shared/PageHeader'
import { FileDropzone } from '@/components/shared/FileDropzone'
import { Card, Skeleton } from '@/components/ui/Card'
import { ProcessingStatusBadge, Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { formatCurrency, formatDate } from '@/lib/utils'
import type { BankStatement } from '@/types'

export function BankStatementsPage() {
  const queryClient = useQueryClient()
  const [activeStatement, setActiveStatement] = useState<BankStatement | null>(null)

  const { data: statements = [], isLoading } = useQuery({ queryKey: ['statements'], queryFn: statementService.getStatements })
  const { data: transactions = [], isLoading: txnsLoading } = useQuery({
    queryKey: ['transactions', activeStatement?.id],
    queryFn: () => statementService.getTransactions(activeStatement?.id),
    enabled: !!activeStatement,
  })

  const uploadMutation = useMutation({
    mutationFn: statementService.uploadStatement,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['statements'] }),
  })

  function handleFiles(files: FileList) {
    Array.from(files).forEach((file) => uploadMutation.mutate(file))
  }

  if (activeStatement) {
    return (
      <div>
        <button onClick={() => setActiveStatement(null)} className="flex items-center gap-1.5 text-sm text-mist-400 hover:text-mist-100 mb-4 transition-colors">
          <ChevronLeft size={15} /> Back to statements
        </button>
        <PageHeader
          title={activeStatement.fileName}
          description={`${activeStatement.bankName} · ${formatDate(activeStatement.periodStart)} – ${formatDate(activeStatement.periodEnd)}`}
        />
        {txnsLoading ? (
          <div className="space-y-2">{Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-12 rounded-xl" />)}</div>
        ) : (
          <Card className="p-0 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-xs text-mist-400 uppercase tracking-wide border-b border-white/[0.06]">
                    <th className="px-4 py-3 font-medium">Date</th>
                    <th className="px-4 py-3 font-medium">Merchant</th>
                    <th className="px-4 py-3 font-medium">Category</th>
                    <th className="px-4 py-3 font-medium text-right">Amount</th>
                    <th className="px-4 py-3 font-medium text-right">Balance</th>
                  </tr>
                </thead>
                <tbody>
                  {transactions.map((t) => (
                    <tr key={t.id} className="border-b border-white/[0.04] last:border-0 hover:bg-white/[0.03]">
                      <td className="px-4 py-3 text-mist-400">{formatDate(t.date)}</td>
                      <td className="px-4 py-3 font-medium text-mist-100 flex items-center gap-2">
                        {t.direction === 'credit' ? <ArrowDownLeft size={14} className="text-flow-400" /> : <ArrowUpRight size={14} className="text-ember-400" />}
                        {t.merchant}
                      </td>
                      <td className="px-4 py-3"><Badge className="bg-white/[0.06] text-mist-300 border border-white/10">{t.category}</Badge></td>
                      <td className={`px-4 py-3 text-right font-figures ${t.direction === 'credit' ? 'text-flow-400' : 'text-mist-100'}`}>
                        {t.direction === 'credit' ? '+' : '-'}{formatCurrency(t.amount)}
                      </td>
                      <td className="px-4 py-3 text-right font-figures text-mist-400">{formatCurrency(t.balanceAfter)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    )
  }

  return (
    <div>
      <PageHeader title="Bank Statements" description="Import PDF, CSV, or Excel statements — transactions get categorized automatically." />

      <Card className="mb-6">
        <FileDropzone accept=".pdf,.csv,.xlsx,.xls" hint="PDF, CSV, or Excel bank statements" onFiles={handleFiles} isBusy={uploadMutation.isPending} />
      </Card>

      {isLoading ? (
        <div className="space-y-2">{Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-20 rounded-[var(--radius-card)]" />)}</div>
      ) : statements.length === 0 ? (
        <EmptyState icon={<Landmark size={22} />} title="No statements yet" description="Upload a statement above to see categorized transactions." />
      ) : (
        <div className="grid gap-3">
          {statements.map((s) => (
            <Card key={s.id} className="flex items-center justify-between hover:bg-white/[0.055] transition-colors cursor-pointer" onClick={() => s.processingStatus === 'complete' && setActiveStatement(s)}>
              <div className="flex items-center gap-4">
                <div className="h-11 w-11 rounded-xl bg-signal-500/10 text-signal-300 flex items-center justify-center shrink-0">
                  <Landmark size={19} />
                </div>
                <div>
                  <div className="font-medium text-mist-100">{s.fileName}</div>
                  <div className="text-xs text-mist-400 mt-0.5">
                    {s.bankName} · {formatDate(s.periodStart)} – {formatDate(s.periodEnd)} · {s.transactionCount} transactions
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <ProcessingStatusBadge status={s.processingStatus} />
                {s.processingStatus === 'complete' && (
                  <Button size="sm" variant="secondary" onClick={(e) => { e.stopPropagation(); setActiveStatement(s) }}>View</Button>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
