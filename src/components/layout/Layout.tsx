import { SidebarProvider } from "@/components/ui/sidebar";
import { AppSidebar } from "./Sidebar";
import { Header } from "./Header";
import { useEffect } from "react";

interface LayoutProps {
  children: React.ReactNode;
}

export function Layout({ children }: LayoutProps) {
  // Ajouter une classe au body pour les transitions globales
  useEffect(() => {
    document.body.classList.add("transition-smooth");
    return () => document.body.classList.remove("transition-smooth");
  }, []);

  return (
    <SidebarProvider>
      <div className="min-h-screen flex w-full bg-background transition-colors duration-300">
        <AppSidebar />
        <div className="flex-1 flex flex-col rounded-lg bg-blue-100 mt-4 mr-4 mb-4 ml-4 p-4">
          <Header />
          <main className="flex-1 p-4 overflow-auto rounded-lg">
            {children}
          </main>
        </div>
      </div>
    </SidebarProvider>
  );
}