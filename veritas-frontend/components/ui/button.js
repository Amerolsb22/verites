import * as React from "react"
import { cn } from "@/lib/utils"

export const buttonVariants = {
  default: "bg-primary text-white hover:bg-primary/90",
  ghost: "bg-transparent hover:bg-muted",
}

export function Button({ className, variant = "default", ...props }) {
  return (
    <button
      className={cn(
        "inline-flex items-center px-4 py-2 rounded-md text-sm font-medium transition-colors focus:outline-none",
        buttonVariants[variant],
        className
      )}
      {...props}
    />
  )
}
