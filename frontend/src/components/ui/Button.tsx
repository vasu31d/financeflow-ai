import { type ButtonHTMLAttributes, forwardRef } from 'react'
import { cn } from '@/lib/utils'

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'ai'
type Size = 'sm' | 'md' | 'lg' | 'icon'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  size?: Size
}

const variantStyles: Record<Variant, string> = {
  primary: 'bg-flow-500 text-void-950 hover:bg-flow-400 shadow-[0_0_0_1px_rgba(45,212,191,0.3)]',
  secondary: 'glass text-mist-100 hover:bg-white/[0.08]',
  ghost: 'text-mist-300 hover:text-mist-100 hover:bg-white/[0.06]',
  danger: 'bg-ember-500/15 text-ember-400 border border-ember-500/30 hover:bg-ember-500/25',
  ai: 'bg-signal-500 text-white hover:bg-signal-400 shadow-[0_0_0_1px_rgba(139,92,246,0.35)]',
}

const sizeStyles: Record<Size, string> = {
  sm: 'h-8 px-3 text-xs gap-1.5',
  md: 'h-10 px-4 text-sm gap-2',
  lg: 'h-12 px-6 text-base gap-2',
  icon: 'h-10 w-10 p-0 justify-center',
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          'inline-flex items-center rounded-[var(--radius-control)] font-medium transition-all duration-150 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none whitespace-nowrap',
          variantStyles[variant],
          sizeStyles[size],
          className
        )}
        {...props}
      />
    )
  }
)
Button.displayName = 'Button'
