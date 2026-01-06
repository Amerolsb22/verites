import * as React from "react"
import { cn } from "@/lib/utils"

export function Tabs({ value, onValueChange, children, className }) {
  return (
    <div className={cn("tabs", className)}>{children}</div>
  )
}

export function TabsList({ children, className }) {
  return <div className={cn("flex gap-2", className)}>{children}</div>
}

export function TabsTrigger({ value, children, className }) {
  return (
    <button data-value={value} className={cn("px-4 py-2 rounded-md", className)}>
      {children}
    </button>
  )
}

export function TabsContent({ value, children, className }) {
  return <div className={cn("mt-4", className)}>{children}</div>
}
