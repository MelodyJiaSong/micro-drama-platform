import { createContext, useContext, type ReactNode } from "react";
import { createPortal } from "react-dom";

// undefined allows standalone component tests. In the app a collapsed branch has no target.
export const NavigationTarget = createContext<HTMLDivElement | null | undefined>(undefined);

export function PageNavigation({ children }: { children: ReactNode }) {
  const target = useContext(NavigationTarget);
  if (target === undefined) return <>{children}</>;
  return target ? createPortal(children, target) : null;
}
