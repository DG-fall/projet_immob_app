import { Bell, User, LogOut, Settings, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/hooks/useAuth";
import { useNavigate } from "react-router-dom";

export function Header() {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="h-14 bg-white border-b border-border flex items-center px-2 shadow-card sticky top-0 z-10 rounded-lg">
      {/* Left: Page Title */}
      <div className="flex items-center space-x-4">
      </div>

      {/* Center: Search */}
      <div className="flex-1 mx-4 hidden md:flex items-center justify-center">
        <div className="relative w-full max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search here"
            className="h-8 pl-9 rounded-md bg-[hsl(210_20%_96%)] border border-[hsl(0_0%_88%)] placeholder:text-[hsl(0_0%_51%)]"
          />
        </div>
      </div>

      {/* Right: Actions */}
      <div className="flex items-center space-x-4">
        {/* Notifications */}
        <Button
          variant="ghost"
          size="icon"
          className="relative hover:bg-transparent hover:opacity-80 transition-all duration-200 h-8 w-8"
        >
          <Bell className="h-5 w-5" />
          <Badge
            variant="destructive"
            className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 text-xs"
          >
            3
          </Badge>
        </Button>

        {/* User Menu */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button
              variant="ghost"
              className="flex items-center space-x-2 hover:bg-transparent hover:opacity-80 transition-all duration-200 rounded-full pr-2 pl-1 py-1"
            >
              <Avatar className="h-7 w-7 ring-2 ring-primary/30 hover:ring-primary transition-all duration-300">
                <AvatarFallback className="bg-gradient-primary text-primary-foreground">AG</AvatarFallback>
              </Avatar>
              <div className="hidden md:block text-left">
                <p className="text-sm font-medium">Agence Immobilière</p>
                <p className="text-xs text-muted-foreground">admin@agence.com</p>
              </div>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 bg-popover shadow-elegant">
            <DropdownMenuLabel className="text-primary font-medium">Mon Compte</DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem className="cursor-pointer hover:bg-accent/20 transition-colors duration-200">
              <User className="mr-2 h-4 w-4 text-primary" />
              Profil
            </DropdownMenuItem>
            <DropdownMenuItem className="cursor-pointer hover:bg-accent/20 transition-colors duration-200">
              <Settings className="mr-2 h-4 w-4 text-primary" />
              Paramètres
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem
              onClick={handleLogout}
              className="cursor-pointer text-destructive hover:bg-destructive/10 transition-colors duration-200"
            >
              <LogOut className="mr-2 h-4 w-4" />
              Se déconnecter
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}