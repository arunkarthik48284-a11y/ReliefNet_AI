import React from "react";
import { cn } from "@/lib/utils";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "danger" | "success" | "ghost" | "outline";
  size?: "sm" | "md" | "lg";
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", type = "button", ...props }, ref) => {
    const variants: Record<string, string> = {
      primary:
        "relative overflow-hidden bg-gradient-to-b from-cyan-400 to-cyan-500 hover:from-cyan-300 hover:to-cyan-400 text-slate-950 font-semibold shadow-[0_0_20px_rgba(6,182,212,0.35),inset_0_1px_0_rgba(255,255,255,0.45)]",
      secondary:
        "bg-slate-800/85 hover:bg-slate-700/85 text-slate-100 border border-white/15 shadow-[inset_0_1px_0_rgba(255,255,255,0.08)] backdrop-blur-md",
      danger:
        "relative overflow-hidden bg-gradient-to-b from-red-500 to-red-600 hover:from-red-400 hover:to-red-500 text-white font-semibold shadow-[0_0_24px_rgba(239,68,68,0.4),inset_0_1px_0_rgba(255,255,255,0.35)]",
      success:
        "bg-gradient-to-b from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-white font-semibold shadow-[0_0_20px_rgba(16,185,129,0.35),inset_0_1px_0_rgba(255,255,255,0.3)]",
      outline:
        "border border-white/20 bg-white/[0.04] hover:bg-white/[0.09] text-slate-100 backdrop-blur-md shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]",
      ghost: "bg-transparent hover:bg-white/[0.08] text-slate-200",
    };
    const sizes: Record<string, string> = {
      sm: "h-8 px-3 text-xs rounded-lg",
      md: "h-9 px-4 text-sm rounded-lg",
      lg: "h-11 px-6 text-sm rounded-xl",
    };
    return (
      <button
        ref={ref}
        type={type}
        className={cn(
          "inline-flex items-center justify-center gap-2 transition-all duration-200 active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 focus-visible:ring-offset-2 focus-visible:ring-offset-[#060A14] disabled:opacity-50 disabled:pointer-events-none",
          variants[variant],
          sizes[size],
          className
        )}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";

export function Card({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("glass-card rounded-2xl text-slate-100 overflow-hidden", className)} {...props} />;
}

export function CardHeader({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn("flex items-center justify-between px-5 py-4 border-b border-white/[0.08]", className)}
      {...props}
    />
  );
}

export function CardContent({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("p-5", className)} {...props} />;
}

export function Badge({
  children,
  tone = "neutral",
  className,
}: {
  children: React.ReactNode;
  tone?: "neutral" | "cyan" | "blue" | "red" | "orange" | "green";
  className?: string;
}) {
  const tones: Record<string, string> = {
    neutral: "bg-slate-800/85 text-slate-200 border-white/15",
    cyan: "bg-cyan-500/15 text-cyan-200 border-cyan-400/35 shadow-[0_0_12px_rgba(6,182,212,0.18)]",
    blue: "bg-blue-500/15 text-blue-200 border-blue-400/35 shadow-[0_0_12px_rgba(59,130,246,0.18)]",
    red: "bg-red-500/15 text-red-200 border-red-400/40 shadow-[0_0_12px_rgba(239,68,68,0.2)]",
    orange: "bg-amber-500/15 text-amber-200 border-amber-400/35 shadow-[0_0_12px_rgba(245,158,11,0.16)]",
    green: "bg-emerald-500/15 text-emerald-200 border-emerald-400/35 shadow-[0_0_12px_rgba(16,185,129,0.18)]",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium backdrop-blur-sm",
        tones[tone],
        className
      )}
    >
      {children}
    </span>
  );
}
