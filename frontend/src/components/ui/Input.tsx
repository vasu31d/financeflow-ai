import { type InputHTMLAttributes, forwardRef, type LabelHTMLAttributes } from 'react'
import { cn } from '@/lib/utils'

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        'h-11 w-full rounded-[var(--radius-control)] bg-void-800/80 border border-white/10 px-3.5 text-sm text-mist-100 placeholder:text-mist-400/70',
        'focus:border-flow-400/60 focus:ring-2 focus:ring-flow-400/20 outline-none transition-colors',
        className
      )}
      {...props}
    />
  )
)
Input.displayName = 'Input'

export function Label({ className, ...props }: LabelHTMLAttributes<HTMLLabelElement>) {
  return <label className={cn('text-xs font-medium text-mist-300 mb-1.5 block', className)} {...props} />
}
