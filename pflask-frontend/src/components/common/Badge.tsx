import React from "react";

interface BadgeProps {
  children: React.ReactNode;
  variant?: "primary" | "success" | "warning" | "info" | "neutral" | "danger" | "secondary";
}

export const Badge: React.FC<BadgeProps> = ({ children, variant = "neutral" }) => {
  const styles: Record<string, { bg: string; color: string; border: string }> = {
    primary: { bg: "rgba(99, 102, 241, 0.18)", color: "#818cf8", border: "1px solid rgba(99, 102, 241, 0.4)" },
    success: { bg: "rgba(22, 163, 74, 0.18)", color: "#4ade80", border: "1px solid rgba(22, 163, 74, 0.4)" },
    warning: { bg: "rgba(202, 138, 4, 0.18)", color: "#facc15", border: "1px solid rgba(202, 138, 4, 0.4)" },
    info: { bg: "rgba(37, 99, 235, 0.18)", color: "#60a5fa", border: "1px solid rgba(37, 99, 235, 0.4)" },
    danger: { bg: "rgba(220, 53, 69, 0.18)", color: "#f87171", border: "1px solid rgba(220, 53, 69, 0.4)" },
    secondary: { bg: "rgba(108, 117, 125, 0.2)", color: "#9ca3af", border: "1px solid rgba(108, 117, 125, 0.4)" },
    neutral: { bg: "var(--code-bg, #1f2028)", color: "var(--text, #9ca3af)", border: "1px solid var(--border, #2e303a)" },
  };

  const current = styles[variant] || styles.neutral;

  return (
    <span
      style={{
        display: "inline-block",
        padding: "3px 8px",
        borderRadius: "4px",
        fontSize: "0.8rem",
        fontWeight: 600,
        backgroundColor: current.bg,
        color: current.color,
        border: current.border,
        fontFamily: "sans-serif",
      }}
    >
      {children}
    </span>
  );
};

export default Badge;
