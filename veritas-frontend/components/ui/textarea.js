import * as React from "react"
import { cn } from "@/lib/utils"

export const Textarea = React.forwardRef(({ className, ...props }, ref) => {
  return (
    <textarea
      ref={ref}
      className={cn("flex w-full rounded-md border p-2 text-sm", className)}
      {...props}
    />
  )
})
Textarea.displayName = "Textarea"
