import { cn } from "@/lib/utils"

type RadialProgressProps = {
  value: number
  size?: number
  thickness?: number
  className?: string
  label?: string
}

const RadialProgress = ({
  value,
  size = 100,
  thickness = 10,
  className,
  label
}: RadialProgressProps) => {
  const radius = size / 2
  const circumference = 2 * Math.PI * (radius - thickness / 2)
  const strokeDashoffset = circumference - (value / 100) * circumference

  return (
    <div className={cn("relative inline-flex items-center justify-center", className)}>
      <svg
        className="transform -rotate-90"
        width={size}
        height={size}
        viewBox={`0 0 ${size} ${size}`}
      >
        <circle
          className="text-secondary"
          strokeWidth={thickness}
          stroke="currentColor"
          fill="transparent"
          r={radius - thickness / 2}
          cx={radius}
          cy={radius}
        />
        <circle
          className="text-primary transition-all duration-1000 ease-in-out"
          strokeWidth={thickness}
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          stroke="currentColor"
          fill="transparent"
          r={radius - thickness / 2}
          cx={radius}
          cy={radius}
        />
      </svg>

    </div>
  )
}

export { RadialProgress }