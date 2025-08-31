import { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Building2,
  Users,
  Home,
  UserCheck,
  FileText,
  CreditCard,
  BarChart3,
  Settings,
  ChevronLeft,
  ChevronRight,
  Menu
} from "lucide-react";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const mainMenuItems = [
  { title: "Dashboard", url: "/", icon: BarChart3 },
  { title: "Agences", url: "/agences", icon: Building2 },
  { title: "Bailleurs", url: "/bailleurs", icon: Users },
  { title: "Biens", url: "/biens", icon: Home },
  { title: "Locataires", url: "/locataires", icon: UserCheck },
  { title: "Contrats", url: "/contrats", icon: FileText },
];

const financialMenuItems = [
  { title: "Paiements", url: "/paiements", icon: CreditCard },
  { title: "Dépenses", url: "/depenses", icon: CreditCard },
  { title: "Reversements", url: "/reversements", icon: CreditCard },
];

export function AppSidebar() {
  const { state, open, setOpen } = useSidebar();
  const collapsed = state === "collapsed";

  const NavMenuItem = ({ item }: { item: typeof mainMenuItems[0] }) => (
    <SidebarMenuItem>
      <SidebarMenuButton asChild>
        <NavLink
          to={item.url}
          end={item.url === "/"}
          className={({ isActive }) =>
            cn(
              "group flex items-center gap-3 px-3.5 py-2.5 rounded-[10px] transition-all duration-200",
              "hover:bg-[hsl(var(--sidebar-accent))] hover:text-white hover:shadow-elegant",
              isActive
                ? "bg-[hsl(var(--sidebar-primary))] text-[hsl(var(--sidebar-primary-foreground))] shadow-elegant font-medium"
                : "text-white/90"
            )
          }
        >
          <item.icon
            className={cn(
              "h-5 w-5 flex-shrink-0 transition-transform duration-300 group-hover:scale-110",
              "text-current"
            )}
          />
          <span className="text-[14px] font-medium leading-5 tracking-tight">{item.title}</span>
        </NavLink>
      </SidebarMenuButton>
    </SidebarMenuItem>
  );

  return (
    <Sidebar
      className={cn(
        "border-r border-sidebar-border bg-sidebar shadow-card transition-all duration-300",
        collapsed ? "w-16" : "w-64"
      )}
      collapsible="icon"
    >
      {/* Header avec logo et toggle */}
      <div className="flex items-center justify-between p-4 border-b border-sidebar-border">
        {!collapsed && (
          <div className="flex items-center gap-3 bg-white rounded-lg px-3 py-2 shadow-sm">
            <div className="w-8 h-8 rounded-md flex items-center justify-center bg-[hsl(var(--sidebar-primary))]">
              <Building2 className="h-5 w-5 text-white" />
            </div>
            <span className="font-semibold text-[16px] text-[hsl(var(--sidebar-background))]">
              RealtivateSync
            </span>
          </div>
        )}
        
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setOpen(!open)}
          className="h-8 w-8 text-white hover:bg-[hsl(var(--sidebar-accent))] hover:scale-110 transition-all duration-300 rounded-full"
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </Button>
      </div>

      <SidebarContent className="px-2 py-4">
        {/* Menu Principal */}
        <SidebarGroup>
          <SidebarGroupLabel className={cn(
            "text-xs font-semibold text-sidebar-foreground/70 mb-2",
            collapsed && "sr-only"
          )}>
            Gestion Principale
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu className="space-y-1">
              {mainMenuItems.map((item) => (
                <NavMenuItem key={item.title} item={item} />
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>

        {/* Menu Financier */}
        <SidebarGroup className="mt-6">
          <SidebarGroupLabel className={cn(
            "text-xs font-semibold text-sidebar-foreground/70 mb-2",
            collapsed && "sr-only"
          )}>
            Gestion Financière
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu className="space-y-1">
              {financialMenuItems.map((item) => (
                <NavMenuItem key={item.title} item={item} />
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>

        {/* Menu Paramètres */}
        <SidebarGroup className="mt-auto">
          <SidebarGroupContent>
            <SidebarMenu>
              <SidebarMenuItem>
                <SidebarMenuButton asChild>
                  <NavLink 
                    to="/parametres"
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-3 px-3.5 py-2.5 rounded-lg transition-all duration-200 group",
                        "hover:bg-transparent hover:text-gray-900 hover:shadow-elegant",
                        isActive 
                          ? "bg-gradient-primary text-white shadow-elegant font-medium" 
                          : "text-gray-800 font-medium"
                      )
                    }
                  >
                    <Settings className={cn(
                      "h-5 w-5 flex-shrink-0 transition-transform duration-300 group-hover:scale-110"
                    )} />
                    <span className="text-[15px] font-medium leading-5 tracking-tight">Paramètres</span>
                  </NavLink>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
    </Sidebar>
  );
}